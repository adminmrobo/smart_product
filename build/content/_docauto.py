# 12~14주 문서 자동화 공용 조각 — 한빛금속(가상) H빔 라인
from html import escape as E

HOURS = [['08–09', 15, 0, 176.2], ['09–10', 16, 0, 176.8], ['10–11', 14, 1, 176.5], ['11–12', 15, 0, 176.9], ['12–13', None, None, None],
         ['13–14', 9, 3, 170.4], ['14–15', 8, 2, 171.8], ['15–16', 13, 1, 176.3], ['16–17', 15, 0, 176.6]]
OVEN6 = [175, 176, 176, 177, 177, 178]
PARETO = [['도장 두께 부족', 24], ['용접 비드 불량', 15], ['치수 이탈', 9], ['스크래치', 7], ['기타', 4]]


def P(t):
    return f'<div class="prompt" data-raw="{E(t)}">{E(t)}</div>'


FIVE = ('<div class="tw"><table class="tb"><tr><th>단계</th><th>누가</th><th>하는 일</th></tr>'
        '<tr><td>① 자료 준비</td><td>사람</td><td>메모·실적표·기록을 모은다 — 매일 바뀌는 것은 이것뿐</td></tr>'
        '<tr><td>② 프롬프트</td><td>사람</td><td>역할 · 자료 · 기준 · 양식 · 금지 — 표준 프롬프트로 등록해 재사용</td></tr>'
        '<tr><td>③ AI 초안</td><td>AI</td><td>문장과 계산 초안</td></tr>'
        '<tr><td>④ 사람 검수</td><td>사람</td><td>숫자 대조 · [추정] 확인 · 안전 문장 확인</td></tr>'
        '<tr><td>⑤ 양식 완성</td><td>사람</td><td>결재 · 보관 · 발송</td></tr></table></div>')

SRC = [('강의 자료', '「문서 자동화 실습: 생산일보에서 SOP까지 생성형 AI로 만들기」 실습 슬라이드(48쪽, 챕터 12~14) · <a href="https://adminmrobo.github.io/ax_for_product_lab/slides/doc_automation.html">ax_for_product_lab</a>'),
       ('공통 사례', '가상 공장 「한빛금속」 H빔 라인 — 모든 수치는 실습용 예시'),
       ('3D 캐릭터', 'fruitfly-lab-expressions · chars3d/lab3d.js v1.0')]
