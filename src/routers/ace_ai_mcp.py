import asyncio
import json
import os
from dotenv import load_dotenv
from typing import List, Dict, Any, Optional
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.responses import StreamingResponse, JSONResponse
from pydantic import BaseModel, Field
from contextlib import asynccontextmanager
import uvicorn

from langchain_naver import ChatClovaX
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from mcp import ClientSession
from mcp.client.sse import sse_client

# --- 1. 설정 및 환경 변수 로드 ---
load_dotenv()

# Request/Response 모델
class ChatRequest(BaseModel):
    prompt: str = Field(..., description="사용자 질문")
    max_iterations: int = Field(default=5, description="최대 반복 횟수")
    stream: bool = Field(default=False, description="스트리밍 응답 여부")


class ChatResponse(BaseModel):
    answer: str = Field(..., description="최종 답변")
    tool_calls: List[Dict[str, Any]] = Field(default=[], description="사용된 도구 목록")
    iterations: int = Field(..., description="실제 반복 횟수")


class HealthResponse(BaseModel):
    status: str
    mcp_connected: bool
    mcp_tools_count: int
    clova_configured: bool

# Clova Studio 모델 설정
LLM_MODEL_CLOVA = "HCX-005" # 스트리밍을 지원하는 LLM 모델 사용

# 환경 변수 (인증 정보)
CLOVASTUDIO_API_KEY = os.getenv("CLOVASTUDIO_API_KEY") 
# CLOVASTUDIO_APIGW_API_KEY = os.getenv("CLOVASTUDIO_APIGW_API_KEY")
CLOVASTUDIO_APP_ID = os.getenv("CLOVASTUDIO-REQUEST-ID") 


# MCP 통합 클래스
class FastMCPClovaXIntegration:
    """FastMCP streamableHttpTransport를 사용하여 ChatClovaX와 MCP 도구를 통합"""
    
    def __init__(
        self,
        clova_api_key: str = CLOVASTUDIO_API_KEY,
        clova_apigw_key: str = CLOVASTUDIO_API_KEY,
        mcp_server_url: str = "http://localhost:8888/sse"
    ):
        self.llm = ChatClovaX(
            clovastudio_api_key=clova_api_key,
            apigw_api_key=clova_apigw_key,
            model=LLM_MODEL_CLOVA,
            temperature=0.7,
            max_tokens=2000
        )
        
        self.mcp_server_url = mcp_server_url
        self.mcp_session: Optional[ClientSession] = None
        self.mcp_tools: List[Dict[str, Any]] = []
        self._read_stream = None
        self._write_stream = None
        self._connected = False
        
    async def connect_mcp_server(self):
        """FastMCP 서버에 streamableHttpTransport로 연결"""
        if self._connected:
            return
        
        print(f"🔌 FastMCP 서버에 연결 중: {self.mcp_server_url}")
        
        try:
            self._read_stream, self._write_stream = await sse_client(
                self.mcp_server_url
            )
            
            self.mcp_session = ClientSession(
                self._read_stream,
                self._write_stream
            )
            
            await self.mcp_session.__aenter__()
            
            init_result = await self.mcp_session.initialize()
            
            print(f"✅ FastMCP 서버 연결 성공!")
            print(f"   서버 이름: {init_result.serverInfo.name}")
            print(f"   서버 버전: {init_result.serverInfo.version}")
            
            await self.fetch_mcp_tools()
            self._connected = True
            
        except Exception as e:
            print(f"❌ MCP 서버 연결 실패: {e}")
            raise
    
    async def fetch_mcp_tools(self):
        """MCP 서버에서 도구 목록을 가져옵니다"""
        try:
            tools_response = await self.mcp_session.list_tools()
            
            self.mcp_tools = []
            
            for tool in tools_response.tools:
                tool_info = {
                    "name": tool.name,
                    "description": tool.description,
                    "inputSchema": tool.inputSchema
                }
                self.mcp_tools.append(tool_info)
            
            print(f"✅ {len(self.mcp_tools)}개의 MCP 도구를 찾았습니다")
            
        except Exception as e:
            print(f"❌ 도구 목록 가져오기 실패: {e}")
            raise
    
    async def call_mcp_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any]
    ) -> str:
        """MCP 도구를 호출합니다"""
        try:
            result = await self.mcp_session.call_tool(tool_name, arguments)
            
            if hasattr(result, 'content') and result.content:
                content_item = result.content[0]
                if hasattr(content_item, 'text'):
                    result_text = content_item.text
                else:
                    result_text = str(content_item)
            else:
                result_text = str(result)
            
            return result_text
            
        except Exception as e:
            error_msg = f"Error calling tool {tool_name}: {str(e)}"
            print(f"❌ {error_msg}")
            return error_msg
    
    def format_tools_for_prompt(self) -> str:
        """도구 정보를 프롬프트 형식으로 포맷"""
        if not self.mcp_tools:
            return "사용 가능한 도구가 없습니다."
        
        tools_text = ["사용 가능한 도구 목록:"]
        
        for i, tool in enumerate(self.mcp_tools, 1):
            schema = tool.get('inputSchema', {})
            properties = schema.get('properties', {})
            required = schema.get('required', [])
            
            param_descriptions = []
            for param_name, param_info in properties.items():
                param_type = param_info.get('type', 'any')
                param_desc = param_info.get('description', '')
                is_required = '(필수)' if param_name in required else '(선택)'
                param_descriptions.append(
                    f"    - {param_name} ({param_type}) {is_required}: {param_desc}"
                )
            
            tool_text = f"""
{i}. 도구명: {tool['name']}
   설명: {tool.get('description', '설명 없음')}
   파라미터:
{chr(10).join(param_descriptions) if param_descriptions else '    없음'}
"""
            tools_text.append(tool_text)
        
        return "\n".join(tools_text)
    
    async def chat_with_tools(
        self,
        user_question: str,
        max_iterations: int = 5
    ) -> Dict[str, Any]:
        """MCP 도구를 활용하여 질문에 답변"""
        tools_description = self.format_tools_for_prompt()
        
        system_prompt = f"""당신은 도구를 활용할 수 있는 유능한 AI 어시스턴트입니다.

{tools_description}

사용자의 질문에 답변하기 위해 도구를 사용해야 한다면, 다음 JSON 형식으로 응답하세요:
{{
    "thought": "이 도구를 사용하는 이유와 계획",
    "action": "use_tool",
    "tool_name": "사용할_도구명",
    "tool_input": {{
        "파라미터명": "값"
    }}
}}

도구 실행 결과를 받으면, 그 결과를 바탕으로 사용자에게 자연스러운 한국어로 답변하세요.
도구를 사용할 필요가 없다면 직접 답변하세요.

중요: 
- 정확한 도구명을 사용하세요
- 필수 파라미터를 모두 포함하세요
- JSON 형식을 정확하게 지켜주세요
"""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_question)
        ]
        
        tool_calls = []
        iteration_count = 0
        
        for iteration in range(max_iterations):
            iteration_count += 1
            
            # ClovaX 호출
            response = self.llm.invoke(messages)
            response_text = response.content
            
            # 도구 호출 필요 여부 확인
            tool_call = self._parse_tool_request(response_text)
            
            if tool_call:
                # 도구 호출
                tool_result = await self.call_mcp_tool(
                    tool_call["tool_name"],
                    tool_call["tool_input"]
                )
                
                tool_calls.append({
                    "iteration": iteration + 1,
                    "thought": tool_call.get("thought", ""),
                    "tool_name": tool_call["tool_name"],
                    "tool_input": tool_call["tool_input"],
                    "tool_result": tool_result
                })
                
                # 대화 히스토리에 추가
                messages.append(AIMessage(content=response_text))
                messages.append(HumanMessage(
                    content=f"""도구 '{tool_call['tool_name']}'의 실행 결과:

{tool_result}

위 결과를 바탕으로 사용자의 원래 질문 "{user_question}"에 대해 자연스러운 한국어로 답변해주세요.
더 이상 도구를 사용할 필요가 없다면 최종 답변을 작성하세요."""
                ))
            else:
                # 최종 답변
                return {
                    "answer": response_text,
                    "tool_calls": tool_calls,
                    "iterations": iteration_count
                }
        
        return {
            "answer": f"최대 반복 횟수({max_iterations})에 도달했습니다.\n\n마지막 응답:\n{response_text}",
            "tool_calls": tool_calls,
            "iterations": iteration_count
        }
    
    async def chat_with_tools_stream(
        self,
        user_question: str,
        max_iterations: int = 5
    ):
        """스트리밍 방식으로 답변 생성"""
        tools_description = self.format_tools_for_prompt()
        
        system_prompt = f"""당신은 도구를 활용할 수 있는 유능한 AI 어시스턴트입니다.

{tools_description}

사용자의 질문에 답변하기 위해 도구를 사용해야 한다면, 다음 JSON 형식으로 응답하세요:
{{
    "thought": "이 도구를 사용하는 이유와 계획",
    "action": "use_tool",
    "tool_name": "사용할_도구명",
    "tool_input": {{
        "파라미터명": "값"
    }}
}}

도구 실행 결과를 받으면, 그 결과를 바탕으로 사용자에게 자연스러운 한국어로 답변하세요.
"""
        
        messages = [
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_question)
        ]
        
        for iteration in range(max_iterations):
            response = self.llm.invoke(messages)
            response_text = response.content
            
            tool_call = self._parse_tool_request(response_text)
            
            if tool_call:
                # 도구 호출 알림
                yield f"data: {json.dumps({'type': 'tool_call', 'tool_name': tool_call['tool_name'], 'thought': tool_call.get('thought', '')}, ensure_ascii=False)}\n\n"
                
                tool_result = await self.call_mcp_tool(
                    tool_call["tool_name"],
                    tool_call["tool_input"]
                )
                
                yield f"data: {json.dumps({'type': 'tool_result', 'result': tool_result[:200]}, ensure_ascii=False)}\n\n"
                
                messages.append(AIMessage(content=response_text))
                messages.append(HumanMessage(
                    content=f"도구 '{tool_call['tool_name']}'의 실행 결과:\n{tool_result}\n\n위 결과를 바탕으로 답변해주세요."
                ))
            else:
                # 최종 답변
                yield f"data: {json.dumps({'type': 'answer', 'content': response_text}, ensure_ascii=False)}\n\n"
                break
    
    def _parse_tool_request(self, response: str) -> Optional[Dict[str, Any]]:
        """응답에서 도구 호출 요청을 파싱"""
        try:
            response_clean = response.strip()
            
            if "```json" in response_clean:
                start = response_clean.find("```json") + 7
                end = response_clean.find("```", start)
                json_str = response_clean[start:end].strip()
            elif "```" in response_clean:
                start = response_clean.find("```") + 3
                end = response_clean.find("```", start)
                json_str = response_clean[start:end].strip()
            else:
                start_idx = response_clean.find('{')
                end_idx = response_clean.rfind('}') + 1
                
                if start_idx == -1 or end_idx <= start_idx:
                    return None
                
                json_str = response_clean[start_idx:end_idx]
            
            data = json.loads(json_str)
            
            if data.get("action") == "use_tool" and "tool_name" in data:
                return {
                    "thought": data.get("thought", ""),
                    "tool_name": data["tool_name"],
                    "tool_input": data.get("tool_input", {})
                }
                
        except:
            pass
        
        return None
    
    async def cleanup(self):
        """리소스 정리"""
        if self.mcp_session:
            try:
                await self.mcp_session.__aexit__(None, None, None)
                self._connected = False
                print("✅ MCP 세션 종료")
            except Exception as e:
                print(f"⚠️  세션 종료 중 오류: {e}")
    
    @property
    def is_connected(self) -> bool:
        return self._connected


# 전역 통합 인스턴스
integration: Optional[FastMCPClovaXIntegration] = None


# FastAPI 라이프사이클 관리
@asynccontextmanager
async def lifespan(app: FastAPI):
    """앱 시작/종료 시 실행"""
    global integration
    
    # 시작 시
    print("🚀 FastAPI 서버 시작 중...")
    
    CLOVA_API_KEY = os.getenv("CLOVA_API_KEY")
    CLOVA_APIGW_KEY = os.getenv("CLOVA_APIGW_KEY")
    MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/sse")
    
    if not CLOVA_API_KEY or not CLOVA_APIGW_KEY:
        print("⚠️  Warning: CLOVA API 키가 설정되지 않았습니다.")
    
    integration = FastMCPClovaXIntegration(
        clova_api_key=CLOVA_API_KEY or "dummy",
        clova_apigw_key=CLOVA_APIGW_KEY or "dummy",
        mcp_server_url=MCP_SERVER_URL
    )
    
    try:
        await integration.connect_mcp_server()
        print("✅ MCP 서버 연결 완료")
    except Exception as e:
        print(f"⚠️  MCP 서버 연결 실패: {e}")
    
    yield
    
    # 종료 시
    print("🛑 FastAPI 서버 종료 중...")
    if integration:
        await integration.cleanup()


# FastAPI 앱 생성
app = FastAPI(
    title="ChatClovaX + MCP API",
    description="ChatClovaX와 MCP 도구를 통합한 API 서버",
    version="1.0.0",
    lifespan=lifespan
)


# API 엔드포인트들
@app.get("/", response_model=dict)
async def root():
    """루트 엔드포인트"""
    return {
        "message": "ChatClovaX + MCP API Server",
        "version": "1.0.0",
        "endpoints": {
            "chat": "/api/chat_clova",
            "health": "/api/health",
            "tools": "/api/tools"
        }
    }


@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """헬스 체크"""
    global integration
    
    return HealthResponse(
        status="healthy" if integration and integration.is_connected else "degraded",
        mcp_connected=integration.is_connected if integration else False,
        mcp_tools_count=len(integration.mcp_tools) if integration else 0,
        clova_configured=bool(os.getenv("CLOVA_API_KEY"))
    )


@app.get("/api/tools", response_model=List[Dict[str, Any]])
async def list_tools():
    """사용 가능한 MCP 도구 목록"""
    global integration
    
    if not integration or not integration.is_connected:
        raise HTTPException(status_code=503, detail="MCP server not connected")
    
    return integration.mcp_tools


@app.post("/api/chat_clova", response_model=ChatResponse)
async def chat_clova(request: ChatRequest):
    """ChatClovaX를 사용하여 질문에 답변"""
    global integration
    
    if not integration:
        raise HTTPException(status_code=503, detail="Service not initialized")
    
    if not integration.is_connected:
        try:
            await integration.connect_mcp_server()
        except Exception as e:
            raise HTTPException(status_code=503, detail=f"Failed to connect to MCP server: {str(e)}")
    
    try:
        if request.stream:
            # 스트리밍 응답
            return StreamingResponse(
                integration.chat_with_tools_stream(
                    request.prompt,
                    request.max_iterations
                ),
                media_type="text/event-stream"
            )
        else:
            # 일반 응답
            result = await integration.chat_with_tools(
                request.prompt,
                request.max_iterations
            )
            
            return ChatResponse(
                answer=result["answer"],
                tool_calls=result["tool_calls"],
                iterations=result["iterations"]
            )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing request: {str(e)}")


# 실행
if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )