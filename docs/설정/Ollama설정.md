**Ollama + Continue.dev 최적 조합 (2026년 8월 기준)**

현재 가장 추천되는 조합은 **Qwen 계열 코더 모델**을 역할별로 분리하는 것입니다.  
Autocomplete(탭 완성)와 Chat/Edit을 **다른 모델**로 쓰는 게 핵심입니다.

### 1. 추천 조합 (하드웨어별)

| 하드웨어 | Autocomplete (탭 완성) | Chat / Edit / Apply | 비고 |
|---------|------------------------|---------------------|------|
| **8GB VRAM / 16GB RAM** | `qwen2.5-coder:1.5b` | `qwen2.5-coder:7b` | 가장 많이 쓰는 실사용 조합 |
| **12~16GB VRAM** | `qwen2.5-coder:1.5b` | `qwen2.5-coder:14b` | 품질↑ 속도 균형 좋음 |
| **24GB+ VRAM** | `qwen2.5-coder:1.5b` | `qwen3-coder:30b` | 현재 최고 성능 (MoE, 활성 파라미터 3.3B) |
| Embeddings | `nomic-embed-text` | - | 코드베이스 검색용 |

- **Autocomplete**는 무조건 가벼운 FIM 모델(`1.5b`)을 쓰는 게 좋습니다. 큰 모델을 쓰면 지연이 커집니다.
- **Chat/Edit**는 Qwen2.5-Coder 또는 최신 **Qwen3-Coder 30B**가 압도적으로 강합니다.

### 2. 모델 설치 명령어

```bash
# 필수
ollama pull qwen2.5-coder:1.5b
ollama pull nomic-embed-text

# Chat용 (하나 선택)
ollama pull qwen2.5-coder:7b          # 8GB급
# 또는
ollama pull qwen2.5-coder:14b         # 16GB급
# 또는 (추천 고성능)
ollama pull qwen3-coder:30b           # 24GB급 (가장 좋음)
```

### 3. Continue 설정 (`~/.continue/config.yaml`)

```yaml
name: Local Optimal
version: 0.0.1
schema: v1

models:
  # Chat / Edit용
  - name: Qwen Coder (Chat)
    provider: ollama
    model: qwen2.5-coder:7b          # ← 여기만 바꿔서 사용
    # model: qwen3-coder:30b
    apiBase: http://localhost:11434
    roles:
      - chat
      - edit
      - apply
    defaultCompletionOptions:
      temperature: 0.1
      contextLength: 8192

  # Autocomplete용 (고정 추천)
  - name: Qwen Autocomplete
    provider: ollama
    model: qwen2.5-coder:1.5b
    apiBase: http://localhost:11434
    roles:
      - autocomplete

  # Embeddings
  - name: Nomic Embed
    provider: ollama
    model: nomic-embed-text
    roles:
      - embed
```

### 4. 추가 팁

- **속도 최적화**: Autocomplete 옵션에서 `debounceDelay: 150~250`으로 설정하면 더 쾌적합니다.
- **메모리 부족 시**: `contextLength`를 4096~8192로 낮추세요.
- **한국어 + 코드**: Qwen 계열이 압도적으로 좋습니다 (주석·설명 모두 한국어 지원 우수).
- 더 강력한 추론이 필요하면 Chat 쪽에 `deepseek-r1:32b`를 추가로 넣고 전환해서 써도 됩니다.

**요약 최종 추천**
- 일반 사용자 → `qwen2.5-coder:1.5b` + `qwen2.5-coder:7b`
- 고사양 → `qwen2.5-coder:1.5b` + `qwen3-coder:30b`

이 조합이 현재 속도와 품질 밸런스가 가장 좋습니다.

**Continue.dev 고급 설정법** (2026년 기준, `config.yaml` 중심)

Continue.dev는 이제 **`config.yaml`**이 공식 표준입니다 (`config.json`은 deprecated).  
고급 설정은 주로 `~/.continue/config.yaml`에서 이루어지며, 저장 즉시 자동 반영됩니다.

### 1. 기본 구조 + 역할(Roles) 분리 (가장 중요)

```yaml
name: Advanced Local Setup
version: 1.0.0
schema: v1

models:
  # Chat / Edit / Apply용
  - name: Qwen Coder Chat
    provider: ollama
    model: qwen3-coder:30b          # 또는 qwen2.5-coder:14b
    apiBase: http://localhost:11434
    roles:
      - chat
      - edit
      - apply
    capabilities:
      - tool_use                    # Agent 모드 필수
    defaultCompletionOptions:
      temperature: 0.1
      contextLength: 16384
      maxTokens: 4096
      top_p: 0.9

  # Autocomplete 전용 (가벼운 모델 필수)
  - name: Fast Autocomplete
    provider: ollama
    model: qwen2.5-coder:1.5b
    roles:
      - autocomplete
    autocompleteOptions:
      debounceDelay: 150            # 입력 후 지연 (ms)
      maxPromptTokens: 1024
      prefixPercentage: 0.3
      maxSuffixPercentage: 0.2
      onlyMyCode: true
      useRecentlyEdited: true

  # Embeddings
  - name: Nomic Embed
    provider: ollama
    model: nomic-embed-text
    roles:
      - embed
```

### 2. 고급 옵션 상세

#### defaultCompletionOptions (모델 파라미터 제어)
```yaml
defaultCompletionOptions:
  contextLength: 8192          # 메모리 부족 시 낮추기
  temperature: 0.1             # 코드는 0.0~0.2 추천
  top_p: 0.9
  top_k: 40
  maxTokens: 2048
  stop: ["\n\n", "```"]        # 불필요한 출력 방지
  keepAlive: 3600              # Ollama 모델 메모리 유지 시간(초)
```

#### autocompleteOptions (탭 완성 튜닝)
- `debounceDelay`: 150~300 추천 (너무 낮으면 과부하)
- `onlyMyCode: true` → 외부 라이브러리 코드 제외
- `useImports` / `useRecentlyEdited` / `useRecentlyOpened`로 컨텍스트 품질 향상

#### capabilities (수동 지정)
```yaml
capabilities:
  - tool_use       # Agent 모드 활성화
  - image_input    # 비전 모델용
```

### 3. Rules (시스템 프롬프트 / 행동 규칙)

```yaml
rules:
  - "항상 한국어로 답변하고, 코드 주석도 한국어로 작성해."
  - "TypeScript를 기본으로 사용하고, any 타입은 절대 쓰지 마."
  - "변경 전 반드시 이유를 설명하고, 위험한 명령은 확인을 요청해."
  - "파일 삭제나 대량 수정 시 항상 사용자 확인을 받아."
```

프로젝트별로 `.continue/rules/` 폴더에 마크다운 파일을 만들어 관리할 수도 있습니다.

### 4. Custom Prompts (슬래시 명령어)

```yaml
prompts:
  - name: review
    description: 코드 리뷰 요청
    prompt: |
      이 코드를 보안, 성능, 가독성 관점에서 리뷰해 주세요.
      문제점을 우선순위별로 나열하고 개선 코드를 제시하세요.

  - name: test
    description: 유닛 테스트 생성
    prompt: |
      선택된 함수에 대한 완전한 유닛 테스트를 작성해 주세요.
      Jest + TypeScript 스타일로.
```

사용법: 채팅창에서 `/review` 입력

### 5. Context Providers & MCP Servers

```yaml
context:
  - provider: codebase
    params:
      nRetrieve: 30
      nFinal: 5
  - provider: diff
  - provider: terminal
  - provider: problems

mcpServers:
  - name: filesystem
    command: npx
    args: ["-y", "@modelcontextprotocol/server-filesystem", "/path/to/project"]
```

### 6. 시스템 메시지 커스터마이징 (모드별)

```yaml
models:
  - name: My Agent
    # ...
    chatOptions:
      baseSystemMessage: "당신은 시니어 풀스택 개발자입니다."
      baseAgentSystemMessage: "체계적으로 문제를 분석하고 단계별로 해결하세요."
      basePlanSystemMessage: "명확하고 실행 가능한 계획을 세워주세요."
```

### 7. 기타 고급 기능

| 기능 | 설명 |
|------|------|
| **Secrets** | `${{ secrets.API_KEY }}` 형태로 `.env` 또는 `~/.continue/.env`에서 관리 |
| **Workspace 설정** | 프로젝트 루트에 `.continue/` 폴더 → 프로젝트 전용 규칙/모델 |
| **config.ts** | TypeScript로 프로그래밍 방식 확장 (거의 필요 없음) |
| **requestOptions** | 프록시, 인증서, 헤더, timeout 등 세밀 제어 |
| **YAML Anchors** | 중복 설정 재사용 (`&defaults` + `<<: *defaults`) |

### 8. Ollama 전용 최적화 팁

1. 메모리 부족 오류 → `contextLength` 낮추기
2. 모델이 자주 언로드되면 → `keepAlive: 86400` (24시간)
3. GPU 레이어 조절 → Ollama Modelfile에서 `PARAMETER num_gpu 35` 등 설정
4. 원격 Ollama 사용 시 → `apiBase: http://서버IP:11434`

### 추천 워크플로우

1. 위 예시처럼 **역할 분리**부터 시작
2. `rules`로 코딩 스타일 고정
3. Autocomplete 옵션 미세 조정
4. Agent 모드 쓸 때만 `tool_use` 활성화
5. 자주 쓰는 작업은 `/prompt`로 등록

이 설정들을 조합하면 Continue.dev를 Cursor급으로 커스터마이징할 수 있습니다.  
특정 부분(예: Agent 모드, MCP, Rules 심화)을 더 자세히 알고 싶으면 말씀해주세요!