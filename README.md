# hwp-mcp

Claude Code / Claude Desktop 에서 한글 **HWPX** 문서를 제어하는 MCP 서버. [python-hwpx](https://github.com/airmang/python-hwpx) 라이브러리를 래핑해 읽기·편집·생성·검증을 모두 tool 로 노출한다.

- **세션 기반**: `open_document` 가 `doc_id` 를 돌려주고, 이후 모든 편집 tool 은 그 핸들로 작업. `save_document` 호출 전까지 디스크에 반영되지 않음.
- **27개 tool**: 단락·섹션·표·머리말/바닥글 편집, 텍스트 치환, Markdown/HTML 내보내기, 스키마·패키지 검증, unpack/pack, 템플릿 분석.
- Python 3.11+, `uv` 로 의존성 관리.

## 설치

```bash
cd /Users/yongnampark/workspace/hwp-mcp
uv sync
```

## Claude 전역 등록

```bash
claude mcp add hwp-mcp --scope user -- \
  uv --directory /Users/yongnampark/workspace/hwp-mcp run hwp-mcp
```

등록 후 `claude mcp list` 에서 `hwp-mcp` 가 보이면 끝. 새 세션에서 바로 사용 가능.

## 사용 예시 (Claude 프롬프트)

```
빈 HWPX 문서를 만들고 "테스트 문단"을 추가한 다음 /tmp/out.hwpx 로 저장해.
```

```
/tmp/template.hwpx 를 열어서 "성명 > right" 에 "홍길동", "소속 > right" 에 "플랫폼팀" 을 채우고 /tmp/filled.hwpx 로 저장해.
```

```
/tmp/doc.hwpx 를 읽어서 markdown 으로 요약해줘.
```

## Tool 목록

| 카테고리 | Tools |
|---|---|
| 세션 | `open_document`, `new_document`, `save_document`, `close_document`, `list_open_documents` |
| 구조 | `add_paragraph`, `remove_paragraph`, `add_section`, `remove_section`, `get_outline` |
| 머리말/바닥글 | `set_running_element`, `remove_running_element` |
| 표 | `add_table`, `set_cell_text`, `merge_cells`, `split_merged_cell`, `fill_by_path`, `find_cell_by_label`, `get_table_map` |
| 텍스트 | `replace_text`, `find_runs` |
| 내보내기 | `export_document` |
| 검증 | `validate_schema`, `validate_package` |
| 아카이브 | `unpack_hwpx_archive`, `pack_hwpx_archive`, `analyze_hwpx_template` |

## 개발

```bash
uv run pytest            # 유닛/통합 테스트
uv run hwp-mcp           # stdio 서버 수동 실행 (Claude 없이)
uv run mcp dev src/hwp_mcp/server.py   # MCP Inspector 로 검사
```

## 제한사항

python-hwpx 자체 제약을 그대로 상속:
- `add_shape()` / `add_control()` 은 한글이 요구하는 자식 요소를 모두 생성하지 않음 (raw 접근 미노출).
- HWP(v5 바이너리) 포맷·암호화 HWPX 미지원.
- 이미지 삽입은 `doc.add_image(bytes, format)` 수준만 존재하며, 본 MCP 에서는 tool 로 노출하지 않음.

## 라이선스

python-hwpx 의 비상용 라이선스를 따른다. 상용 사용은 python-hwpx 저작권자의 별도 허가가 필요.
