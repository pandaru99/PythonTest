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


**“fail exceeds model's context length” 오류 해결법**

이 오류는 **보낸 프롬프트(코드 + 채팅 기록 + 컨텍스트)의 토큰 수가 모델이 현재 로드된 context length를 초과**했을 때 발생합니다.

Continue.dev + Ollama 조합에서 가장 흔한 원인입니다.

### 1. 현재 설정된 Context 길이 확인

터미널에서 실행:

```bash
ollama ps
```

`CONTEXT` 열을 보세요.  
보통 **4096** 또는 **2048**로 되어 있으면 바로 초과됩니다.

또는:

```bash
ollama show 모델이름
```

### 2. 해결 방법 (추천 순서)

#### 방법 A. Ollama 전체 기본 Context 늘리기 (가장 간단)

1. Ollama를 완전히 종료
2. 환경 변수 설정 후 재시작

**Windows (PowerShell 관리자):**
```powershell
$env:OLLAMA_CONTEXT_LENGTH = "16384"
ollama serve
```

영구적으로 설정하려면 시스템 환경 변수에 `OLLAMA_CONTEXT_LENGTH=16384` 추가.

**추천 값**
- 8GB VRAM → `8192`
- 12~16GB VRAM → `16384`
- 24GB+ → `32768` 또는 `65536`

#### 방법 B. Continue.dev 설정에서 맞추기

`~/.continue/config.yaml`에서 해당 모델에 추가:

```yaml
models:
  - name: Qwen Coder
    provider: ollama
    model: qwen2.5-coder:7b   # 사용 중인 모델
    apiBase: http://localhost:11434
    roles:
      - chat
      - edit
      - apply
    defaultCompletionOptions:
      contextLength: 16384      # Ollama와 동일하게 맞추기
      maxTokens: 2048
```

저장 후 Continue 재로드.

#### 방법 C. 모델별로 영구 설정 (Modelfile)

```bash
# Modelfile 생성
echo FROM qwen2.5-coder:7b > Modelfile
echo PARAMETER num_ctx 16384 >> Modelfile

ollama create qwen2.5-coder-16k -f Modelfile
```

이후 Continue에서 `model: qwen2.5-coder-16k`로 변경.

### 3. 추가 팁 (즉시 해결)

- **새 채팅**을 시작하세요 (이전 대화 기록이 쌓여서 초과되는 경우가 많음)
- `@codebase`나 큰 파일을 여러 개 붙이지 마세요
- 긴 파일을 참조할 때는 필요한 부분만 선택해서 보내세요
- Continue에서 `contextLength`를 Ollama보다 **조금 작게** 설정하는 것도 안전합니다

### 빠른 체크리스트

1. `ollama ps`로 현재 CONTEXT 확인
2. `OLLAMA_CONTEXT_LENGTH=16384`로 재시작
3. Continue `config.yaml`의 `contextLength`도 동일하게 맞춤
4. 새 채팅으로 테스트

VRAM이 부족하면 context를 너무 크게 잡으면 다시 메모리 오류가 납니다.  
사용 중인 GPU 모델과 VRAM 용량을 알려주시면 최적 값을 더 정확하게 알려드릴게요.

최종 수정 파일
**수정된 Continue.dev `config.yaml`** (16GB AMD 최적화 버전)

아래 내용을 그대로 복사해서 `~/.continue/config.yaml`에 붙여넣으세요.

```yaml
name: Local Coding (16GB AMD)
version: 0.0.1
schema: v1

models:
  # 메인 채팅 / 코드 편집 / Apply
  - name: Qwen2.5-Coder 7B
    provider: ollama
    model: qwen2.5-coder:7b
    apiBase: http://localhost:11434
    roles:
      - chat
      - edit
      - apply
    capabilities:
      - tool_use
    defaultCompletionOptions:
      contextLength: 8192          # 16GB AMD 안정성 우선 (16384는 VRAM 부족 시 크래시 위험)
      temperature: 0.1
      top_p: 0.9
      top_k: 40
      maxTokens: 2048
      keepAlive: 3600

  # 실시간 자동완성 (가벼운 모델)
  - name: Qwen2.5-Coder 1.5B (Autocomplete)
    provider: ollama
    model: qwen2.5-coder:1.5b
    apiBase: http://localhost:11434
    roles:
      - autocomplete
    autocompleteOptions:
      disable: false
      maxPromptTokens: 1024
      debounceDelay: 200
      onlyMyCode: true
      prefixPercentage: 0.3
      maxSuffixPercentage: 0.2

  # 임베딩 (파일/코드베이스 검색용)
  - name: Nomic Embed
    provider: ollama
    model: nomic-embed-text
    roles:
      - embed

# 코딩 규칙
rules:
  - "항상 한국어로 답변하고, 코드 주석도 한국어로 작성해."
  - "TypeScript를 기본으로 사용하고, any 타입은 절대 쓰지 마."
  - "변경 전 반드시 이유를 설명하고, 위험한 명령은 확인을 요청해."
  - "파일 삭제나 대량 수정 시 항상 사용자 확인을 받아."
```

### 주요 수정 사항

| 항목 | 변경 내용 | 이유 |
|------|-----------|------|
| `contextLength` | 16384 → **8192** | 16GB AMD에서 안정성 우선 (VRAM 부족 시 크래시 방지) |
| `defaultCompletionOptions` | 모델 안으로 이동 | 최신 schema에서 올바른 위치 |
| `capabilities` | 메인 모델에만 적용 | tool_use는 Agent 모드용 |
| `autocompleteOptions` | 약간 조정 | 반응 속도 개선 |
| 최상위 중복 옵션 제거 | 정리 | 문법 오류 방지 |

### 추가 권장 사항 (AMD 16GB)

1. Ollama 시작 시 context 고정:
```bash
set OLLAMA_CONTEXT_LENGTH=8192
ollama serve
```

2. 메모리 부족이 계속되면 `contextLength: 4096`으로 더 낮추세요.

3. 더 높은 품질이 필요하면 나중에 `qwen2.5-coder:14b`로 바꿔보세요 (VRAM 여유 있을 때).

이 설정으로 저장한 뒤 Continue에서 **Reload Config** 해주세요.  
문제가 있으면 바로 말씀해주세요!

**Ollama VRAM 최적화 방법** (16GB AMD 기준)

VRAM이 부족하면 속도가 급격히 떨어지거나 크래시가 납니다.  
가장 효과적인 방법부터 정리했습니다.

### 1. 가장 중요한 3가지 (즉시 적용)

| 우선순위 | 방법 | 효과 | 추천 값 (16GB) |
|---------|------|------|---------------|
| 1 | **Context Length 줄이기** | VRAM 절약 효과 가장 큼 | 4096 ~ 8192 |
| 2 | **양자화 선택** | 모델 크기 자체를 줄임 | Q4_K_M (기본) |
| 3 | **Flash Attention + KV Cache 양자화** | KV Cache VRAM 30~50% 감소 | 활성화 |

### 2. 환경 변수로 최적화 (추천 설정)

Ollama를 완전히 종료한 후 아래 변수를 설정하세요.

**Windows (PowerShell 또는 시스템 환경 변수)**
```powershell
$env:OLLAMA_CONTEXT_LENGTH = "8192"
$env:OLLAMA_FLASH_ATTENTION = "1"
$env:OLLAMA_KV_CACHE_TYPE = "q8_0"          # f16 → q8_0으로 절반 수준 감소
$env:OLLAMA_NUM_PARALLEL = "1"              # 동시 요청 1개로 제한
$env:OLLAMA_MAX_LOADED_MODELS = "1"         # 한 번에 모델 1개만 로드
$env:OLLAMA_KEEP_ALIVE = "30m"              # 30분 후 언로드 (메모리 회수)
$env:OLLAMA_GPU_OVERHEAD = "1073741824"     # 1GB 여유 확보 (안정성)
```

그 후 `ollama serve` 실행.

### 3. Modelfile로 모델별 최적화

```bash
# Modelfile 예시
FROM qwen2.5-coder:7b
PARAMETER num_ctx 8192
PARAMETER num_gpu 99          # 가능한 한 많이 GPU에 올리기 (-1은 자동)
PARAMETER num_batch 512
```

```bash
ollama create qwen-coder-opt -f Modelfile
```

### 4. 실시간 모니터링

```bash
# 현재 사용량 확인
ollama ps

# AMD의 경우
rocm-smi          # Linux
# 또는 Windows Task Manager → GPU → Dedicated Memory
```

`PROCESSOR` 열에서 **100% GPU**가 나와야 정상입니다.  
CPU 비율이 높으면 VRAM이 부족해서 일부가 시스템 메모리로 넘어간 상태입니다.

### 5. 16GB AMD에서 현실적인 가이드

| 모델 | 추천 Context | 예상 VRAM | 비고 |
|------|--------------|-----------|------|
| qwen2.5-coder:1.5b | 8192~16384 | ~2~3GB | 자동완성용 최적 |
| qwen2.5-coder:7b | **4096~8192** | ~6~8GB | 메인 채팅용 추천 |
| qwen2.5-coder:14b | 4096 | ~10~12GB | 여유 있을 때만 |
| 32B 이상 | 비추천 | 거의 불가능 | CPU 오프로딩 심함 |

### 6. 추가 팁

- **브라우저·게임 종료**: Chrome/Discord 등이 VRAM을 많이 먹습니다.
- **모델 하나만 유지**: `OLLAMA_MAX_LOADED_MODELS=1`
- **긴 대화 시 새 채팅**: 이전 기록이 쌓이면 Context를 초과합니다.
- AMD Windows의 경우 Vulkan이 더 안정적인 경우가 있습니다:
  ```powershell
  $env:OLLAMA_GPU_OVERIDE = "vulkan"   # 철자 주의 (OVERIDE)
  ```

### 7. Continue.dev와 함께 쓸 때

Continue 설정에서 `contextLength`를 Ollama와 **동일하거나 조금 작게** 맞추세요.  
지금은 **8192**가 16GB AMD에서 가장 안정적입니다.

---

**우선 적용 추천 순서**
1. `OLLAMA_CONTEXT_LENGTH=8192` + Flash Attention + KV Cache q8_0 설정
2. Continue config의 `contextLength: 8192`로 맞추기
3. `ollama ps`로 100% GPU 확인

이 설정을 적용한 뒤에도 VRAM이 부족하면 알려주세요. 더 공격적으로 줄여드리겠습니다.

