# TODO - Stash Sorter - GitHub Release Preparation

## Overview
GitHub에 공개하기 위한 프로젝트 정리 작업입니다. 범용적 기능만 남기고 완성도를 높입니다.

---

## 진행 상황 요약 (2025-12-19)

### ✅ 완료된 작업 (2025-12-19 완료)

- **Phase 1**: 파일 정리 및 .gitignore 설정 ✅
  - 미사용 파일 삭제 (v2, tests/ 전체)
  - 빈 디렉토리 제거 (configs/, queries/)
  - 캐시 파일 정리 (280MB 제거)
  - .gitignore 업데이트 및 영어 주석 적용
  - .env.example 파일 생성

- **Phase 2**: 템플릿 시스템 개선 ✅
  - `templates/` 디렉토리 생성
  - `builtin_templates.json` 생성 (기존 4개 템플릿 영어화)
  - `user_templates.json` 생성
  - `lib/template_manager.py` 구현 완료
  - `create_sorted_group_interactive.py`에 템플릿 저장 기능 추가
  - `create_sorted_group_template.py` 삭제 (기능 통합됨)

- **Phase 3**: 캐시 자동 정리 ✅
  - `lib/cache_manager.py` 구현
  - `run.py`에 finally 블록으로 자동 정리 추가
  - 프로그램 종료 시 자동으로 캐시 파일 삭제

- **Phase 4**: UI 영어화 ✅
  - `run.py` 영어화 완료
  - `create_sorted_group_interactive.py` 영어화 완료
  - `create_sorted_group.py` 주요 메시지 영어화
  - `manage_group.py` 주요 메시지 영어화
  - 모든 Python 파일 문법 검증 통과 ✓

- **Phase 5**: 최종 검증 ✅
  - 모든 Python 파일 문법 검증 통과
  - 삭제된 파일 참조 없음 확인
  - 디렉토리 구조 정리 완료

### 📦 최종 프로젝트 구조
```
stashsorter/
├── .env.example          # [NEW]
├── .gitignore            # [UPDATED]
├── run.py                # [UPDATED] 영어화, 캐시 정리
├── lib/
│   ├── cache_manager.py   # [NEW]
│   ├── template_manager.py # [NEW]
│   └── ... (기존 파일들)
├── scripts/
│   ├── create_sorted_group.py              # [UPDATED] 영어화
│   ├── create_sorted_group_interactive.py  # [UPDATED] 영어화
│   └── manage_group.py                     # [UPDATED] 영어화
├── templates/            # [NEW]
│   ├── builtin_templates.json
│   └── user_templates.json
├── cache/                # (빈)
└── logs/                 # (빈)
```

### 🔄 남은 작업
- README.md 영어로 재작성 (선택사항)

---

## Phase 1: 사용되지 않는 파일 정리 및 gitignore 설정 ✅ 완료

### 1.1 Import 분석 결과 기반 파일 정리

#### 삭제 대상 파일 (실행 플로우에 미포함)
- [ ] `scripts/create_sorted_group_v2.py` 삭제
  - 이유: run.py에서 호출되지 않는 독립 스크립트
  - 검증: grep으로 다른 곳에서 import하는지 재확인

- [ ] `tests/test_interleaved.py` 삭제
  - 이유: 개발 중 테스트용 스크립트, 프로덕션 불필요

- [ ] `tests/check_order.py` 삭제
  - 이유: 개발 중 검증용 스크립트, 프로덕션 불필요

- [ ] `tests/run_multiple_tests.py` 삭제
  - 이유: 개발 중 테스트용 스크립트, 프로덕션 불필요

- [ ] `tests/` 디렉토리 삭제 (빈 디렉토리가 됨)
  - 검증: 위 파일들 삭제 후 디렉토리 내용 확인
  - `__init__.py` 등 다른 파일 없는지 확인 후 삭제

#### 보관 대상 파일 (실제 사용 중)
- `scripts/create_sorted_group.py` - interactive에서 함수 import
- `scripts/create_sorted_group_template.py` - interactive에서 TEMPLATES import
- `scripts/create_sorted_group_interactive.py` - run.py에서 직접 호출
- `scripts/manage_group.py` - run.py에서 직접 호출

### 1.2 기타 불필요 파일/디렉토리 처리

#### 빈 디렉토리 확인 및 처리
- [ ] `configs/` 디렉토리 확인
  - 현재 상태: 빈 디렉토리
  - 조치: 삭제

- [ ] `queries/` 디렉토리 확인
  - 현재 상태: 빈 디렉토리
  - 조치: 삭제

- [ ] `logs/` 디렉토리 확인
  - 현재 상태: 빈 디렉토리
  - 조치: 보존 (런타임에 로그 파일 생성됨)
  - .gitignore에 logs/*.log 이미 포함됨

#### 캐시 파일 정리
- [ ] `cache/` 디렉토리 확인
  - 현재 상태: scenes_*.json, sorted_*.json 파일들 (약 280MB)
  - 조치: 파일들 삭제 (디렉토리는 보존)
  - 이유: 런타임에 생성되는 임시 데이터, Git에 포함 불필요

#### 기타 프로젝트 문서 파일 처리
- [ ] `output.log` 파일 확인 및 삭제
  - 이유: 개발 중 생성된 로그 파일

- [ ] `SUMMARY.md` 파일 삭제

- [ ] `__pycache__/` 디렉토리 확인
  - 조치: 삭제 (이미 .gitignore에 포함됨)

### 1.3 .gitignore 보강

- [ ] `.gitignore`에 추가할 항목들:
  ```gitignore
  # 캐시 파일
  cache/*.json
  cache/*.pkl

  # 임시 로그
  *.log
  output.log

  # 개발 중 생성 파일
  SUMMARY.md

  # Python 컴파일 캐시
  __pycache__/
  *.pyc
  *.pyo

  # ./docs 연관 자료 모음

  # README를 제외한 문서들

  # ./.claude 폴더
  ``더

### 1.4 .env 파일 처리

- [ ] `.env.example` 파일 생성
  - 내용:
    ```bash
    # Stash Server Configuration
    STASH_URL=http://localhost:9999/graphql
    STASH_API_KEY=your_api_key_here

    # Optional Settings
    LOG_LEVEL=INFO
    DRY_RUN=false
    ```

- [ ] `.env` 파일이 .gitignore에 포함되어 있는지 재확인
  - 이미 포함: ✓
  - API 키 보안 검증 완료

---

## Phase 2: 템플릿 시스템 개선 (기존 하드코딩 → 사용자 정의)

### 2.1 현재 템플릿 시스템 분석

**현재 구조:**
- `scripts/create_sorted_group_template.py`에 `TEMPLATES` 딕셔너리가 하드코딩됨
- 4개 템플릿:
  1. interleaved_folder_basename
  2. interleaved_folder_path
  3. random_folder_rating_desc
  4. random_studio_rating_desc

**문제점:**
- 사용자가 템플릿을 추가/수정할 수 없음
- 코드 수정 없이는 확장 불가능

### 2.2 새로운 템플릿 시스템 설계

#### 템플릿 저장 위치
- [ ] `templates/` 디렉토리 생성 (프로젝트 루트)
- [ ] JSON 형식으로 템플릿 저장: `templates/sort_templates.json`

#### 템플릿 JSON 스키마 설계
```json
{
  "templates": [
    {
      "id": "user_template_001",
      "name": "My Custom Sort",
      "description": "Description of sorting logic",
      "sort_keys": [
        ["files.0.parent_folder.path", "interleaved"],
        ["files.0.basename", "asc"]
      ],
      "created_at": "2025-12-19T10:30:00",
      "is_builtin": false
    }
  ]
}
```

### 2.3 기존 템플릿 마이그레이션

- [ ] 기존 `TEMPLATES` 딕셔너리를 JSON으로 변환
  - interleaved_folder_basename → JSON
  - interleaved_folder_path → JSON
  - random_folder_rating_desc → JSON
  - random_studio_rating_desc → JSON
  - `is_builtin: true` 플래그 추가

- [ ] `templates/builtin_templates.json` 생성
  - 기본 제공 템플릿 (삭제 불가)

- [ ] `templates/user_templates.json` 생성
  - 사용자 생성 템플릿 (초기값: 빈 배열)

### 2.4 템플릿 관리 라이브러리 구현

- [ ] `lib/template_manager.py` 생성
  - 클래스: `TemplateManager`

  **메서드:**
  - [ ] `__init__()`: builtin + user 템플릿 로드
  - [ ] `list_templates() -> List[Dict]`: 전체 템플릿 목록
  - [ ] `get_template(template_id: str) -> Dict`: ID로 템플릿 조회
  - [ ] `save_template(name, description, sort_keys) -> str`: 새 템플릿 저장
  - [ ] `delete_template(template_id: str) -> bool`: 사용자 템플릿 삭제 (builtin은 거부)
  - [ ] `validate_template(template_dict) -> bool`: 스키마 검증

  **파일 구조:**
  - builtin: `templates/builtin_templates.json` (읽기 전용)
  - user: `templates/user_templates.json` (읽기/쓰기)

### 2.5 UI 워크플로우 개선

#### 기존 워크플로우 (create_sorted_group_interactive.py)
1. 필터 설정
2. 씬 조회
3. **템플릿 선택 OR 개별 설정**
4. 정렬
5. 미리보기
6. 그룹 생성

#### 새 워크플로우 추가
1. 필터 설정
2. 씬 조회
3. **템플릿 선택 OR 개별 설정**
4. 정렬
5. 미리보기
6. **[NEW] "현재 정렬을 템플릿으로 저장하시겠습니까?"**
   - 예 → 템플릿 이름/설명 입력 → 저장
   - 아니오 → 계속
7. 그룹 생성

#### UI 수정 사항

- [ ] `create_sorted_group_interactive.py` 수정
  - [ ] `TemplateManager` import 추가
  - [ ] Phase 2 정렬 완료 후, "템플릿으로 저장" 옵션 추가
  - [ ] 저장 선택 시:
    - 템플릿 이름 입력 (input_text)
    - 템플릿 설명 입력 (input_text, optional)
    - `template_manager.save_template()` 호출
    - 성공 메시지 출력

- [ ] `create_sorted_group_template.py` 수정
  - [ ] 하드코딩된 `TEMPLATES` 딕셔너리 제거
  - [ ] `TemplateManager` 사용으로 변경
  - [ ] `select_template()` 함수 수정:
    - `template_manager.list_templates()` 호출
    - builtin/user 구분 표시 (예: "[Built-in]", "[Custom]")

### 2.6 템플릿 관리 메뉴 추가 (선택 사항)

- [ ] `run.py` 메인 메뉴에 "템플릿 관리" 옵션 추가 (선택)
  - 템플릿 목록 보기
  - 템플릿 삭제 (user만)
  - 템플릿 내보내기/가져오기 (향후)

### 2.7 기존 파일 정리

- [ ] `scripts/create_sorted_group_template.py` 처리 결정
  - 옵션 A: 파일 삭제 (기능이 template_manager로 통합됨)
  - 옵션 B: 파일 보존하되 deprecated 주석 추가
  - **권장: 옵션 A (완전 삭제)**

---

## Phase 3: 캐시 데이터 자동 정리

### 3.1 현재 캐시 동작 분석

**현재 상태:**
- `cache/` 디렉토리에 JSON 파일 누적
- 파일명: `scenes_YYYYMMDD_HHMMSS.json`, `sorted_YYYYMMDD_HHMMSS.json`
- 프로그램 종료 시 자동 삭제 없음 → 계속 쌓임

**문제점:**
- 디스크 공간 낭비 (현재 280MB)
- 오래된 캐시 파일 수동 관리 필요

### 3.2 자동 정리 로직 설계

#### 정리 시점 옵션
1. **프로그램 시작 시**: 이전 세션의 오래된 캐시 정리
2. **프로그램 종료 시**: 현재 세션의 캐시 정리
3. **둘 다**: 시작 시 + 종료 시

**권장: 프로그램 종료 시 정리 (현재 세션 데이터만)**

#### 정리 전략
- **전체 삭제**: `cache/` 내 모든 JSON 파일 삭제
- **보존 정책** (선택): 최근 N개 세션만 보존 (예: 최근 3개)

**권장: 전체 삭제 (간단하고 명확)**

### 3.3 구현 계획

#### 캐시 정리 함수 추가
- [ ] `lib/cache_manager.py` 생성

  **함수:**
  - [ ] `get_cache_files() -> List[Path]`: cache/*.json 파일 목록
  - [ ] `clean_cache(keep_recent: int = 0)`: 캐시 정리
    - `keep_recent=0`: 모두 삭제
    - `keep_recent=3`: 최근 3개 세션 보존
  - [ ] `get_cache_size() -> int`: 캐시 총 크기 (bytes)
  - [ ] `get_cache_file_count() -> int`: 캐시 파일 개수

#### run.py 수정
- [ ] `run.py` 메인 함수 수정
  - [ ] `try-finally` 블록 추가
  - [ ] `finally` 블록에서 `clean_cache()` 호출
  - [ ] 정리 완료 메시지 출력 (옵션)

  **예시 코드:**
  ```python
  def main():
      try:
          # 기존 메인 로직
          ...
      except KeyboardInterrupt:
          print_warning("사용자 취소")
      finally:
          # 캐시 정리
          from lib.cache_manager import clean_cache
          clean_cache()
  ```

#### create_sorted_group_interactive.py 수정
- [ ] 현재 캐시 저장 로직 검토
  - 현재: 씬 조회 후 `scenes_{timestamp}.json` 저장
  - 현재: 정렬 후 `sorted_{timestamp}.json` 저장
  - 유지: 미리보기 기능에 필요하므로 저장 자체는 유지
  - 추가: 함수 종료 시 자동 정리는 run.py에서 처리됨

### 3.4 사용자 옵션 추가 (선택 사항)

- [ ] `.env`에 캐시 정리 설정 추가 (선택)
  ```bash
  # Cache management
  AUTO_CLEAN_CACHE=true
  KEEP_RECENT_SESSIONS=0
  ```

- [ ] `lib/config.py`에 설정 추가
  - `auto_clean_cache: bool`
  - `keep_recent_sessions: int`

- [ ] `run.py`에서 설정 반영
  ```python
  if config.auto_clean_cache:
      clean_cache(keep_recent=config.keep_recent_sessions)
  ```

**권장: 이 옵션은 생략 (항상 자동 정리로 단순화)**

### 3.5 예외 처리

- [ ] 캐시 정리 실패 시 프로그램 종료 방지
  - `clean_cache()` 내부에서 예외 처리
  - 실패해도 경고 로그만 출력하고 계속 진행

  **예시:**
  ```python
  def clean_cache():
      try:
          # 파일 삭제 로직
          ...
      except Exception as e:
          logger.warning(f"Cache cleanup failed: {e}")
          # 프로그램 종료는 하지 않음
  ```

---

## Phase 4: UI 언어 영어 변경

### 4.1 변경 범위 분석

#### 파일별 한글 사용 현황
1. **lib/ui_helpers.py**: UI 함수들 (메뉴, 프롬프트)
2. **scripts/create_sorted_group.py**: 필터/정렬 빌더 함수
3. **scripts/create_sorted_group_template.py**: 템플릿 이름/설명
4. **scripts/create_sorted_group_interactive.py**: 워크플로우 메시지
5. **scripts/manage_group.py**: 그룹 관리 메시지
6. **run.py**: 메인 메뉴

#### 변경 전략
- **코드 내 모든 한글 문자열 → 영어 변경**
- **변수명/함수명은 그대로 (이미 영어)**
- **주석은 영어로 변경**

### 4.2 파일별 변경 계획

#### 4.2.1 lib/ui_helpers.py

**변경 대상 함수:**
- [ ] `select_from_menu()`: 기본 프롬프트 메시지
- [ ] `confirm()`: "y/n" 메시지
- [ ] `input_text()`: 프롬프트 (함수는 수정 불필요, 호출 시 영어 전달)
- [ ] `input_number()`: 프롬프트
- [ ] `display_summary()`: 출력 포맷
- [ ] `display_progress()`: 진행 표시 메시지
- [ ] `print_*()` 함수들: 이미 인자로 받으므로 수정 불필요

**예시 변경:**
```python
# Before
"선택하세요"
"계속하시겠습니까?"

# After
"Select an option"
"Do you want to continue?"
```

#### 4.2.2 scripts/create_sorted_group.py

**변경 대상:**
- [ ] `build_scene_filter()`:
  - 필터 타입 메뉴: "별점 필터" → "Rating Filter"
  - 조건 프롬프트: "별점을 입력하세요" → "Enter rating value"
  - 비교 연산자: "보다 큼" → "Greater than"

- [ ] `build_sort_keys()`:
  - 정렬 필드 메뉴: "별점" → "Rating"
  - 정렬 방향: "오름차순" → "Ascending", "내림차순" → "Descending"

- [ ] `_get_field_display_name()` 함수:
  - 필드명 한글 매핑 → 영어 매핑
  ```python
  # Before
  "rating100": "별점"
  "play_count": "재생횟수"

  # After
  "rating100": "Rating"
  "play_count": "Play Count"
  ```

#### 4.2.3 scripts/create_sorted_group_template.py

**변경 대상:**
- [ ] `TEMPLATES` 딕셔너리 (Phase 2에서 JSON으로 변경 시 함께 처리)
  - `name`: 한글 → 영어
  - `description`: 한글 → 영어

  **예시:**
  ```json
  {
    "name": "Interleaved by Folder, Sorted by Filename",
    "description": "Randomly interleave folders, sort files within each folder by name"
  }
  ```

- [ ] `select_template()` 함수: 메시지 영어 변경
  - "정렬 템플릿 선택" → "Select Sorting Template"

#### 4.2.4 scripts/create_sorted_group_interactive.py

**변경 대상:**
- [ ] Phase 헤더 메시지:
  - "Phase 1: 필터 설정 및 씬 조회" → "Phase 1: Filter Setup and Scene Query"
  - "Phase 2: 정렬 방식 선택" → "Phase 2: Select Sorting Method"

- [ ] 진행 메시지:
  - "씬 검색 중..." → "Searching scenes..."
  - "정렬 중..." → "Sorting..."
  - "그룹 생성 중..." → "Creating group..."

- [ ] 메뉴 옵션:
  - "템플릿 사용" → "Use Template"
  - "개별 설정" → "Custom Sort"
  - "확인 - 그룹 생성 진행" → "Confirm - Proceed to Group Creation"
  - "다시 정렬" → "Re-sort"
  - "취소" → "Cancel"

- [ ] 에러/경고 메시지:
  - "조건에 맞는 씬이 없습니다" → "No scenes found matching criteria"
  - "정렬 실패" → "Sorting failed"

#### 4.2.5 scripts/manage_group.py

**변경 대상:**
- [ ] 메뉴 옵션:
  - "재생한 씬 제거" → "Remove Played Scenes"
  - "그룹 재정렬" → "Re-sort Group"

- [ ] 진행 메시지:
  - "제거 대상" → "Scenes to remove"
  - "제거 완료" → "Removal complete"

#### 4.2.6 run.py

**변경 대상:**
- [ ] 메인 메뉴:
  - "정렬 그룹 생성" → "Create Sorted Group"
  - "그룹 관리" → "Manage Group"
  - "종료" → "Exit"

- [ ] 배너/헤더:
  - "Stash Sorter" → 유지 (이미 영어)
  - ASCII Art → 유지

### 4.3 일괄 변경 전략

#### 변경 순서
1. 먼저 **주요 키워드 매핑표** 작성
2. 파일별로 순차 변경 (테스트 용이)
3. 각 파일 변경 후 syntax check

#### 주요 키워드 매핑표 (예시)

| 한글 | 영어 |
|------|------|
| 선택하세요 | Select |
| 입력하세요 | Enter |
| 계속 | Continue |
| 취소 | Cancel |
| 확인 | Confirm |
| 완료 | Complete |
| 실패 | Failed |
| 성공 | Success |
| 별점 | Rating |
| 재생횟수 | Play Count |
| 정렬 | Sort |
| 필터 | Filter |
| 그룹 | Group |
| 씬 | Scene |
| 검색 중 | Searching |
| 생성 중 | Creating |

### 4.4 테스트 계획

- [ ] 각 스크립트 독립 실행 테스트
  - `python run.py`: 메인 메뉴 확인
  - 정렬 그룹 생성 플로우: 각 단계 메시지 확인
  - 그룹 관리 플로우: 메시지 확인

- [ ] DRY_RUN 모드로 전체 워크플로우 테스트
  - 영어 메시지가 정상 출력되는지 확인
  - 깨진 문자 없는지 확인

---

## Phase 5: 최종 검증 및 문서 업데이트

### 5.1 코드 품질 검증

- [ ] 모든 Python 파일 문법 검증
  ```bash
  python -m py_compile lib/*.py
  python -m py_compile scripts/*.py
  python -m py_compile run.py
  ```

- [ ] Import 검증
  - 삭제한 파일을 import하는 곳 없는지 확인
  - `grep -r "create_sorted_group_v2" .`
  - `grep -r "test_interleaved" .`

- [ ] 실행 테스트
  - [ ] `python run.py` 실행
  - [ ] 메인 메뉴 표시 확인
  - [ ] 정렬 그룹 생성 플로우 (DRY_RUN)
  - [ ] 그룹 관리 플로우 (DRY_RUN)

### 5.2 디렉토리 구조 최종 확인

**최종 디렉토리 구조:**
```
stashsorter/
├── .env                      # gitignore (사용자가 생성)
├── .env.example              # [NEW] 예제 파일
├── .gitignore                # [UPDATED] 캐시 등 추가
├── requirements.txt
├── README.md                 # [TO UPDATE]
├── PRD.md
├── TRD.md                    # [TO UPDATE]
├── TODO.md                   # [CURRENT FILE]
├── CLAUDE.md
├── run.py                    # [UPDATED] 영어화, 캐시 정리
├── lib/
│   ├── __init__.py
│   ├── config.py             # [UPDATED] .env.example 반영
│   ├── logger.py
│   ├── stash_client.py
│   ├── sorters.py
│   ├── ui_helpers.py         # [UPDATED] 영어화
│   ├── validators.py
│   ├── template_manager.py   # [NEW]
│   └── cache_manager.py      # [NEW]
├── scripts/
│   ├── __init__.py
│   ├── create_sorted_group.py              # [UPDATED] 영어화
│   ├── create_sorted_group_interactive.py  # [UPDATED] 영어화, 템플릿 저장
│   └── manage_group.py                     # [UPDATED] 영어화
├── templates/                # [NEW]
│   ├── builtin_templates.json
│   └── user_templates.json
├── cache/                    # (빈 디렉토리, JSON 파일들은 삭제됨)
├── logs/                     # (빈 디렉토리, 런타임 생성)
└── docs/
    └── stashapp/graphql/...
```

**삭제된 항목:**
- ~~`scripts/create_sorted_group_v2.py`~~
- ~~`scripts/create_sorted_group_template.py`~~ (기능 통합)
- ~~`tests/` 전체~~
- ~~`configs/`~~
- ~~`queries/`~~
- ~~`output.log`~~
- ~~`SUMMARY.md`~~
- ~~`__pycache__/`~~

### 5.3 README.md 업데이트

- [ ] README.md 영어로 재작성
  - 프로젝트 소개 (영어)
  - 주요 기능 (영어)
  - 설치 방법 (영어)
    - `.env.example` 복사 설명 추가
  - 사용 방법 (영어)
    - 새 템플릿 시스템 설명 추가
  - 템플릿 사용법 섹션 추가
    - Built-in templates 소개
    - Custom template 생성 방법

**README.md 구조 (초안):**
```markdown
# Stash Sorter

Multi-criteria scene sorting and group creation tool for Stash.

## Features
- Advanced multi-level sorting
- Interleaved and random sorting
- Template system for reusable sort patterns
- Interactive CLI workflow
- Dry-run mode for safe testing

## Installation
1. Clone repository
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env`
4. Configure your Stash API key in `.env`

## Usage
Run `python run.py` and follow the interactive menu.

### Built-in Templates
- Interleaved by folder
- Random by studio
- (등등)

### Creating Custom Templates
1. Select "Custom Sort" in workflow
2. Configure your sorting rules
3. Choose "Save as template"
4. Template saved to `templates/user_templates.json`

## Configuration
See `.env.example` for available options.

## License
MIT
```

### 5.4 TRD.md 삭제
### 5.5 PRD.md 삭제

---

## Phase 6: Git 커밋 준비

### 6.1 변경사항 그룹화

#### Commit 1: 파일 정리
- 삭제: 미사용 파일들
- 추가: .env.example
- 수정: .gitignore

#### Commit 2: 템플릿 시스템 구현
- 추가: lib/template_manager.py
- 추가: templates/builtin_templates.json
- 추가: templates/user_templates.json
- 수정: create_sorted_group_interactive.py (템플릿 저장 기능)
- 삭제: create_sorted_group_template.py (기능 통합)

#### Commit 3: 캐시 자동 정리
- 추가: lib/cache_manager.py
- 수정: run.py (finally 블록 추가)

#### Commit 4: UI 영어화
- 수정: run.py, lib/ui_helpers.py
- 수정: scripts/*.py (모든 스크립트)

#### Commit 5: 문서 업데이트
- 수정: README.md (영어로 재작성)
- 수정: TRD.md, PRD.md

### 6.2 .gitignore 최종 확인

- [ ] `.env` 파일 확인
  - 실제 API 키 포함 여부 확인
  - .gitignore에 포함되어 있는지 재확인
  - **절대 커밋 금지**

- [ ] `cache/` 디렉토리
  - JSON 파일들이 .gitignore에 포함되어 있는지 확인
  - 빈 디렉토리는 `.gitkeep` 파일로 추적 (선택)

### 6.3 GitHub 업로드 전 체크리스트

- [ ] 모든 테스트 통과
- [ ] README.md 영어 버전 완성
- [ ] .env.example 존재
- [ ] .env 파일은 .gitignore에 포함
- [ ] API 키 등 민감 정보 없음
- [ ] 캐시 파일 없음
- [ ] 불필요한 파일 삭제 완료
- [ ] 영어 UI 테스트 완료

---

## Phase 7: 추가 개선 사항 (선택적)

### 7.1 LICENSE 파일 추가
- [ ] LICENSE 파일 생성 (MIT 권장)

### 7.2 CONTRIBUTING.md 추가 (선택)
- [ ] 기여 가이드라인 작성

### 7.3 GitHub Actions CI 설정 (선택)
- [ ] Python 문법 검사 자동화
- [ ] Import 검증 자동화

### 7.4 예제 스크린샷 추가 (선택)
- [ ] 메인 메뉴 스크린샷
- [ ] 정렬 워크플로우 스크린샷
- [ ] README.md에 이미지 삽입

---

## 진행 상황 요약

### 완료
- [x] 프로젝트 분석 완료
- [x] 사용되지 않는 파일 식별
- [x] 캐시 파일 현황 파악
- [x] 템플릿 시스템 현황 분석

### 진행 중
- [ ] TODO.md 작성 (현재 파일)

### 대기 중
- [ ] 실제 구현 작업 (사용자 승인 대기)

---

## 작업 시 주의사항

1. **백업**: 작업 시작 전 현재 상태 백업
2. **점진적 진행**: Phase별로 완료 후 테스트
3. **커밋 분리**: 각 Phase별 독립적 커밋
4. **API 키 보안**: .env 파일 절대 커밋 금지
5. **영어 일관성**: UI 메시지 톤 통일 (formal vs casual 결정)
6. **테스트**: 각 단계마다 DRY_RUN 테스트
7. **문서 동기화**: 코드 변경 시 즉시 문서 업데이트

---

## 완료 후 확인사항

- [ ] `python run.py` 정상 실행
- [ ] 모든 메뉴가 영어로 표시
- [ ] 템플릿 저장/불러오기 작동
- [ ] 캐시 자동 정리 작동
- [ ] .env.example 존재
- [ ] README.md 영어 버전 완성
- [ ] 민감 정보 없음
- [ ] Git에 불필요한 파일 없음
