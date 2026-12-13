# 9주차 · 무엇이 강도를 정하고, 얼마에 만들 것인가 — 시멘트 공장 (SHAP · 회귀 기준선 · 원가 최적화)
# 숫자 출처: analysis/w09_cement.py (6주차 교안 실습 지침서 셀 5~20 · 별지 OLS · Colab 회귀 코드를 그대로 재현)
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from _kit import KIT, data

GL = {
 'SHAP': ['SHAP(샵)', '방법', '예측값을 「기준값 + 변수마다의 몫」으로 나눠 보여주는 방법입니다. 몫을 모두 더하면 예측값과 같습니다.'],
 '기준값': ['기준값', '개념', '아무 정보가 없을 때의 예측, 곧 전체 배치의 평균 예측 강도입니다. 이 데이터에서 45.97 MPa입니다.'],
 '회귀분석': ['회귀분석(OLS)', '방법', '결과(강도)를 변수들의 직선 합으로 설명하는 식을 찾습니다. 계수는 「다른 변수를 고정했을 때」의 효과입니다.'],
 'p값': ['p값', '지표', '「이 변수가 실제로 영향이 없다면 이런 계수가 나올 확률」입니다. 0.05보다 작으면 우연으로 보기 어렵다고 판단합니다.'],
 '파생 변수': ['파생 변수', '방법', '원래 데이터를 계산해 새로 만든 변수입니다. 오늘은 성분 분석값으로 LSF·SM·AM·C3S를 만듭니다.'],
 '교란변수': ['교란변수', '함정', '두 변수를 함께 움직여 가짜 관계를 만드는 숨은 원인입니다. 데이터에 없으면 SHAP에도 나타나지 않습니다.'],
 '확인 카드 A': ['확인 카드 A', '도구', 'AI가 중요하다고 한 변수를 실제로 바꿔도 되는지 점검하는 다섯 질문입니다. 판정은 채택·보류·제외.'],
 '목적함수': ['목적함수', '최적화', '작게(또는 크게) 만들고 싶은 값의 계산식입니다. 오늘은 시멘트 1톤 원가(원/톤)입니다.'],
 '제약조건': ['제약조건', '최적화', '답이 반드시 지켜야 하는 조건입니다. 예측 강도 ≥ 목표 + 마진, 석고 3~6%, SO3 ≤ 3.5%.'],
 '안전 마진': ['안전 마진', '최적화', '예측 오차에 대비해 목표보다 높게 잡는 여유입니다. 1.65 × RMSE = 2.9 MPa.'],
 '차분 진화': ['차분 진화', '최적화', '후보 배합 여러 개를 섞고 고쳐 가며 세대를 거듭해 좋은 답을 찾는 탐색법입니다. 계단 모양 예측(트리 모델)에도 씁니다.'],
 '외삽': ['외삽', '함정', '학습 데이터 범위 밖을 예측하는 것입니다. AI는 배운 적 없는 곳에서 자신 있게 틀립니다.'],
 '파레토 경계': ['파레토 경계', '최적화', '같은 강도에서 이보다 싼 배합은 없는 점들을 이은 선입니다. 기울기가 강도 1 MPa의 값입니다.'],
}

CH = {
 'slug': 'w09', 'num': '09',
 'title': '무엇이 강도를 정하고, 얼마에 만들 것인가',
 'eyebrow': '9주차 · SECTION 3 · 분석 · 시멘트 공장',
 'desc': '스마트 제조 9주차 — 시멘트 2,000배치로 회귀분석 기준선을 세우고, SHAP으로 AI 예측의 이유를 나누고, 확인 카드 A로 바꿔도 되는 변수를 고른 뒤, 목표 강도를 지키는 가장 싼 배합을 차분 진화로 찾습니다.',
 'q': 'AI가 「이번 배치는 49.3 MPa」라고 말했다. 왜 그런지, 그리고 얼마에 만들어야 하는지 답할 수 있을까?',
 'lead': '7주차가 「어디서」였다면 오늘은 「왜」와 「얼마에」입니다. 1부는 AI에게 이유를 묻고(회귀 기준선 → SHAP → 확인 카드 A), 2부는 그 답을 원가 계산식에 넣어 가장 싼 배합을 찾습니다. 숫자는 모두 수업용 가상 데이터로 다시 계산한 값입니다.',
 'scene_alt': '시멘트 공장 3D. 원료 사일로, 회전 가마(킬른), 클링커 냉각기, 분쇄기(밀), 석고·슬래그 혼합, 출하 사일로 순서로 흐른다. 벽 앞에는 SHAP 중요도 막대가, 바닥에는 슬래그 단가 세 가지의 최적 배합 막대가 서 있다.',
 'scene_hud': '3D · 시멘트 공장 — 가마와 분쇄기, 오른쪽의 배합 막대를 눌러 보세요',
 'scene_opts': {'cam': [2, 16, 27], 'target': [0, 1, -1]},
 'kpis': [('0.70', 'XGBoost 강도 예측 R² (오차 1.8 MPa)', 'g'), ('45.97', 'SHAP 기준값 (평균 예측, MPa)', 'a'), ('58,400', '기준 배합 1톤 원가 (원)', 'm'), ('1,436원', '강도 1 MPa를 더 올리는 값', 'r')],
 'hero_talk': [
   ('doc', 'e08', '오늘 공장은 시멘트 공장입니다. 배치 2,000개의 28일 압축강도를 AI가 이미 맞힙니다. 남은 질문은 「왜」와 「얼마에」예요.'),
   ('robo', 'e19', '강도가 목표면 클링커를 95%로! 제일 강한 배합이 제일 좋은 배합입니다!'),
   ('fly', 'e09', '클링커가 제일 비싸. 필요한 만큼만 강하고 가장 싼 배합이 따로 있을걸.'),
   ('asst', 'e12', '회귀분석으로 기준선부터 세우고, SHAP으로 쪼개 볼게요!'),
 ],
 'three': ['시멘트 강도를 맞히는 AI에게 「왜 그렇게 예측했나」를 변수별 몫(SHAP)으로 묻고, 그중 실제로 바꿔도 되는 변수만 골라 가장 싼 배합을 찾습니다.',
           'AI가 많이 본 변수와 바꾸면 결과가 바뀌는 변수는 다릅니다. 그 차이를 모르고 처방하면 원료가 나쁜 날 강도가 미달합니다.',
           '업무에서는 「목표 42.5 MPa + 마진 2.9를 지키며 1톤 54,791원」 같은 배합 제안서와, 단가가 바뀌면 다시 돌리는 계산표가 됩니다.'],
 'abbr': [('SHAP', 'SHapley Additive exPlanations', '예측을 변수별 몫으로 나누는 방법'), ('OLS', 'Ordinary Least Squares', '최소제곱 회귀분석'),
          ('R²', 'coefficient of determination', '강도 변동의 몇 %를 설명하나'), ('RMSE', 'Root Mean Squared Error', '예측이 평균적으로 틀리는 크기(MPa)'),
          ('LSF·SM·AM', 'Lime Saturation Factor · Silica Modulus · Alumina Modulus', '석회포화도·실리카율·알루미나율'),
          ('C3S', 'tricalcium silicate', '강도를 주로 내는 광물(규산삼석회), 보그 계산으로 추정'), ('MPa', 'megapascal', '압축강도 단위')],
 'why': [('블랙박스는 안 쓰인다', '「모델이 그렇게 말했습니다」로는 품질팀장도 운전원도 움직이지 않습니다. 신뢰·진단·개선 모두 이유가 필요합니다.'),
         ('중요 ≠ 원인', '분쇄 전력도, 가마 온도도 SHAP 상위에 오지만 둘 다 그대로 바꾸면 안 되는 변수입니다.'),
         ('가장 강한 ≠ 가장 좋은', '원가를 붙이는 순간 답이 바뀝니다. 그리고 단가가 바뀌면 또 바뀝니다.')],
 'big_lead': '두 부분입니다. 1부의 결론(채택된 변수)이 2부의 입력이 됩니다.',
 'big': [('① 기준선 (9.1~9.3)', '회귀분석 · R² · p값 · 계수의 함정'), ('② AI의 이유 (9.4~9.8)', 'SHAP 공식 · 워터폴 · 비스웜 · 의존도 · 파생 변수'),
         ('③ 걸러내기 (9.9~9.10)', '중요 ≠ 원인 · 상관된 짝 · 교란 · 확인 카드 A'), ('④ 처방 (9.11~9.15)', '원가식 · 마진 · 차분 진화 · 단가 시나리오 · 파레토 · 검증')],
 'glossary': GL,
 'subs': [
  {'id': 'sec-9-1', 'title': '모델은 49.3 MPa라고 말했다 — 그런데 왜?', 'tags': ['문제 제기', '연결: 4주 회귀 · 7주 「어디서」'],
   'pair': ('일상으로 치면', '내비가 「이 길이 12분 빠릅니다」라고만 하면 반신반의합니다. 「사고가 나서 저 길이 막혔다」고 하면 따릅니다.',
            '시멘트 공장에서는', '「28일 강도 49.3 MPa 예상」. 품질팀장의 다음 질문은 언제나 「평소보다 높네, 왜?」입니다.'),
   'body': ['우리는 이미 강도를 맞힐 수 있습니다. 배치 2,000개로 학습한 XGBoost는 시험용 400배치에서 강도 변동의 70%를 설명하고(R² 0.701), 평균 1.8 MPa쯤 틀립니다.',
            '그런데 설명 없는 예측에는 세 가지 비용이 따릅니다. <b>신뢰</b> — 운전원은 근거 없는 추천을 따르지 않습니다. <b>진단</b> — 강도 미달 배치의 원인을 추적할 수 없습니다. <b>개선</b> — 무엇을 바꿔야 할지 알 수 없습니다.',
            '오늘 AI가 맡는 일은 셋입니다. 예측(강도를 미리 알려 준다), 해설(예측을 변수별 몫으로 쪼갠다), 탐색(배합 수천 개를 대신 계산한다). 사람은 무엇을 바꿔도 되는지, 목표와 단가를 얼마로 할지, 시험 배치로 확인할지를 판단합니다.'],
   'talk': [('robo', 'e16', '모델이 그렇게 말했습니다! 그걸로 충분하지 않나요?'), ('fly', 'e03', '그럼 강도가 미달하면 뭘 고칠 건데?'), ('doc', 'e07', '그래서 오늘은 「왜」를 숫자로 받는 법부터 배웁니다.')],
   'widget': ('w9-data', '<div class="ptitle">데이터 · cement_batches.csv 2,000행 × 18열 (교육용 가상 데이터)</div><div class="tw" id="dt9"></div><div class="eq" id="dt9-out" aria-live="polite"></div>'),
   'limit': '데이터는 make_data.py(시드 2)로 만든 교육용 가상값입니다. 원료 품질 q는 일부러 CSV에 넣지 않았습니다 — 9.9에서 그 이유가 나옵니다.',
   'quiz': [{'q': '설명 없는 예측의 세 가지 비용이 아닌 것은?', 'o': ['신뢰', '진단', '계산 속도'], 'a': 2, 'why': '신뢰·진단·개선입니다. 계산은 이미 빠릅니다.'}]},

  {'id': 'sec-9-2', 'title': '기준선 먼저 — 분말도 하나로 직선을 그으면', 'tags': ['별지 · 단순 회귀', '방법: OLS'],
   'fx': {'q': '선생님, 「강도 = 27.8 + 0.0049 × 분말도」에서 숫자 두 개는 뭐예요?',
          'school': '일차함수 y = a + bx (중학교 수학)',
          'eq': 'strength = <b>27.8</b> + <b>0.0049</b> × blaine',
          'rows': [('27.8', '절편 a — 분말도가 0일 때의 값(수식상 출발점)'), ('0.0049', '기울기 b — 분말도 1 cm²/g당 강도 변화(MPa)'), ('R² = 0.119', '이 직선이 강도 변동의 12%만 설명한다')],
          'calc': '분말도가 100 cm²/g 오르면 0.0049 × 100 = 0.49 → 약 +0.5 MPa입니다. 분말도 3,800이면 27.8 + 0.0049 × 3,800 ≈ 46.4 MPa로 예측합니다.',
          'comment': '방향과 크기는 알려 주는데, 나머지 88%는 다른 변수가 쥐고 있구나!'},
   'body': ['AI 모델을 믿기 전에, 통계학이 말하는 「단순한 기준선」부터 확인합니다. 엔지니어의 직관은 방향만 알려 줍니다(「곱게 갈면 강해진다」). 회귀분석은 크기를 알려 줍니다.',
            'p값은 0.001보다 작아 우연은 아닙니다. 하지만 같은 분말도에서도 강도가 35~55 MPa로 흩어져 있습니다. 「분말도가 강도를 정한다」는 말은 반쯤 맞고 반쯤 틀렸습니다.'],
   'talk': [('asst', 'e07', '점들이 직선 주변에 엄청 퍼져 있어요.'), ('fly', 'e09', '그러니까 R²가 0.12지. 다른 변수를 넣어 봐야 해.')],
   'widget': ('w9-ols', '<div class="ptitle">산점도 · 분말도 vs 28일 강도 (표본 300배치) + 회귀선</div><div class="cwrap"><svg id="ol9-svg"></svg></div><div class="eq" id="ol9-out" aria-live="polite"></div>'),
   'limit': '산점도는 2,000행 중 무작위 300행만 그렸습니다. 회귀선은 2,000행 전체로 맞춘 식입니다.',
   'quiz': [{'q': 'R² 0.119는 무슨 뜻인가?', 'o': ['분말도가 강도를 11.9 MPa 올린다', '강도 변동의 약 12%를 이 직선이 설명한다'], 'a': 1, 'why': 'R²는 설명 비율입니다. 효과 크기는 기울기(계수)가 말합니다.'}]},

  {'id': 'sec-9-3', 'title': '변수를 넷으로 — 계수는 「다른 것을 고정했을 때」', 'tags': ['별지 · 다변량 회귀 · p값', '함정: 계수 부호'],
   'body': ['분말도에 슬래그·유리석회(free CaO)·가마 온도를 더하면 R²가 0.12에서 0.45로 뜁니다. 계수는 「다른 세 변수를 그대로 두고 그 변수 하나만 바꿨을 때」의 효과입니다.',
            '<div class="tw"><table class="tb"><tr><th>변수</th><th>계수</th><th>읽는 법</th><th>p값</th><th>판정</th></tr>'
            '<tr><td>blaine</td><td class="n">+0.0049</td><td>100 cm²/g당 +0.5 MPa</td><td class="n">&lt; 0.001</td><td>유의</td></tr>'
            '<tr><td>slag</td><td class="n">−17.1</td><td>1%p당 −0.17 MPa</td><td class="n">&lt; 0.001</td><td>유의</td></tr>'
            '<tr><td>free_CaO</td><td class="n">−4.16</td><td>1%p당 −4.2 MPa</td><td class="n">&lt; 0.001</td><td>유의</td></tr>'
            '<tr><td>kiln_temp</td><td class="n">−0.116</td><td>10°C당 −1.2 MPa</td><td class="n">&lt; 0.001</td><td>유의 ⚠ 방향?</td></tr>'
            '<tr><td>Fe2O3 (산화물 모델)</td><td class="n">−0.42</td><td>변화 폭이 작다(표준편차 0.15%)</td><td class="n">0.20</td><td>미유의</td></tr></table></div>',
            '두 가지를 꼭 기억합니다. 첫째, 가마 온도 계수가 음수입니다. 온도를 올리면 반응이 잘 되어 강도가 올라야 하는데 데이터는 반대로 말합니다(9.9에서 풉니다). 둘째, Fe2O3의 p값 0.20은 「효과가 없다」가 아니라 「이 데이터로는 입증할 수 없다」입니다. 미유의 ≠ 무영향.'],
   'talk': [('robo', 'e07', 'p &lt; 0.001이니 온도를 내리면 강도가 오릅니다! 증명 끝!'), ('fly', 'e10', 'p값은 「영향이 있나」만 말해. 「왜」나 「바꾸면 어떻게 되나」는 말 안 해.')],
   'widget': ('w9-coef', '<div class="ptitle">계수 비교 · 같은 단위로 맞추면 (blaine 100, slag 1%p, free CaO 1%p, 온도 10°C)</div><div class="cwrap"><svg id="cf9-svg"></svg></div>'),
   'limit': '네 변수 모델 R² 0.450, 산화물 여섯 변수 모델 R² 0.530은 학습한 2,000행 안에서 잰 값입니다.',
   'quiz': [{'q': 'kiln_temp가 p &lt; 0.001로 유의한데 계수가 음수다. 먼저 의심할 것은?', 'o': ['계산 실수', '교란변수', '가마 고장'], 'a': 1, 'why': '「유의하다」 ≠ 「원인이다」. 방향이 직관과 반대면 숨은 원인부터 의심합니다.'}]},

  {'id': 'sec-9-4', 'title': '중요도에도 종류가 있다 — Gain · 뒤섞기 · SHAP', 'tags': ['비교 표', 'AI · 해설'],
   'body': ['AI 모델이 「어떤 변수를 많이 봤나」를 재는 방법은 여럿이고, 무엇을 재느냐에 따라 순위가 달라집니다.',
            '<div class="tw"><table class="tb"><tr><th>방법</th><th>무엇을 재나</th><th>장점</th><th>주의점</th></tr>'
            '<tr><td>트리 Gain</td><td>그 변수로 데이터를 나눌 때 예측이 얼마나 좋아졌나</td><td>빠름, 기본 제공</td><td>값 종류가 많은 변수를 부풀림</td></tr>'
            '<tr><td>뒤섞기(Permutation)</td><td>그 변수만 섞었을 때 예측이 얼마나 나빠지나</td><td>어떤 모델에도</td><td>함께 움직이는 변수끼리 중요도를 나눠 가짐</td></tr>'
            '<tr><td>SHAP</td><td>예측값을 변수별 몫(+/−)으로 나눈 값</td><td>배치마다 설명 + 올렸나 내렸나</td><td>계산이 무겁고, 원인 증명은 아님</td></tr></table></div>',
            'SHAP은 여럿이 함께 낸 성과를 공정하게 나누는 계산법(섀플리 값)에서 왔습니다. 모든 변수 조합을 만들어 보고, 어떤 변수가 「합류」할 때 예측이 얼마나 변하는지 재서, 모든 순서에 대해 평균 냅니다.'],
   'talk': [('asst', 'e04', '세 명이 조별 과제를 했으면, 각자 몫을 어떻게 나눠야 공정할까요?'), ('doc', 'e10', '누가 먼저 들어왔든 상관없이, 들어올 때마다 늘어난 점수를 평균 내는 겁니다. 그게 섀플리 값이에요.')],
   'quiz': [{'q': '「이 배치는 왜 낮게 예측됐나」를 배치 하나씩 답하는 방법은?', 'o': ['트리 Gain', '뒤섞기', 'SHAP'], 'a': 2, 'why': 'SHAP은 배치마다 변수별 몫과 방향을 줍니다.'}]},

  {'id': 'sec-9-5', 'title': '기준값 + 몫의 합 = 예측 — 워터폴로 한 배치 쪼개기', 'tags': ['SHAP 공식', '실습 1 · 셀 6~7'],
   'fx': {'q': '예측값 = 기준값 + φ₁ + φ₂ + … 에서 φ는 뭐예요?',
          'school': '덧셈과 뺄셈 (초등 수학)',
          'eq': '예측 = <b>기준값</b> + φ<sub>1</sub> + φ<sub>2</sub> + … + φ<sub>n</sub>',
          'rows': [('기준값', '전체 배치의 평균 예측 = 45.97 MPa'), ('φᵢ (파이)', '변수 i의 몫. +면 올림, −면 내림'), ('합 검증', '몫을 다 더하면 예측값과 같다(최대 차이 0.00006)')],
          'calc': '시험용 첫 배치: 45.97 + (SiO2 −2.60) + (CaO −1.50) + (clinker +0.74) + (kiln_temp +0.74) + (free_CaO +0.34) + … = 43.8 MPa.',
          'comment': '덧셈으로 설명이 끝나니까, 품질팀장님한테 한 줄로 말할 수 있겠어요!'},
   'body': ['워터폴 플롯은 기준값에서 출발해 변수별 몫을 폭포처럼 더하고 빼며 예측값에 닿는 그림입니다. 아래는 시험용 400배치 중 첫 배치를 실제로 쪼갠 결과입니다.',
            '품질팀장에게는 이렇게 보고합니다 — 「이 배치는 SiO2가 22.2%로 높고 CaO가 65.0%로 낮아 평균보다 약 4.1 MPa 깎였고, 클링커 비율이 높아 일부를 되찾아 43.8 MPa로 예측됐습니다.」'],
   'talk': [('robo', 'e12', '이제 블랙박스가 아니네요!'), ('fly', 'e09', '모델의 이유야. 공정의 이유는 아직 아니고.')],
   'widget': ('w9-wf', '<div class="ptitle">워터폴 · 시험용 첫 배치 (막대 = 변수의 몫, MPa)</div><div class="cwrap"><svg id="wf9-svg"></svg></div><div class="eq" id="wf9-out" aria-live="polite"></div>'),
   'limit': '몫이 작은 변수 10개는 「나머지」로 묶었습니다. 강의 슬라이드의 배치 #1027(48.1 MPa)은 예시 그림이고, 여기는 실제 계산한 배치입니다.',
   'quiz': [{'q': '기준값 45.97, 몫의 합 −2.17이면 예측은?', 'o': ['43.8 MPa', '48.1 MPa', '45.97 MPa'], 'a': 0, 'why': '45.97 − 2.17 = 43.80 MPa.'}]},

  {'id': 'sec-9-6', 'title': '400배치를 한 장에 — 비스웜과 의존도', 'tags': ['비스웜 · 의존도 플롯', '발견: 분말도 포화'],
   'body': ['비스웜은 점 하나가 배치 하나에서 그 변수가 가져간 몫입니다. 위에 있을수록 전체 영향이 크고, 오른쪽은 강도를 올림, 왼쪽은 내림, 색은 그 변수의 값 크기입니다.',
            '의존도 플롯은 한 변수 값이 변할 때 그 변수의 몫이 어떻게 변하는지 그립니다. 분말도는 약 3,800 cm²/g까지 몫이 쭉 오르다가 그 뒤로 거의 평평해집니다(포화). 더 곱게 갈아도 강도는 크게 늘지 않는데 분쇄 전력비는 계속 오릅니다 — 2부 원가에서 다시 만납니다.'],
   'talk': [('asst', 'e07', '분말도 그래프가 직선이 아니라 꺾여요!'), ('doc', 'e10', '직선 회귀로는 못 잡는 모양입니다. AI 모델을 쓰는 이유가 여기 있어요.')],
   'widget': ('w9-bee', '<div class="ptitle">고르기 · 비스웜(상위 8변수) / 분말도 의존도</div><div class="ctrl" id="be9-bt"></div><div class="cwrap"><svg id="be9-svg"></svg></div><div class="eq" id="be9-out" aria-live="polite"></div>'),
   'limit': '비스웜은 변수마다 시험 배치 140개를 무작위로 골라 그렸습니다. 색 = 값의 순위(빨강 높음, 파랑 낮음).',
   'quiz': [{'q': '분말도 4,100 → 4,200으로 더 갈면?', 'o': ['강도 몫이 크게 오른다', '강도 몫은 거의 그대로, 전력비만 오른다'], 'a': 1, 'why': '3,800 이후는 포화 구간입니다.'}]},

  {'id': 'sec-9-7', 'title': '같은 C3S, 다른 효과 — 상호작용', 'tags': ['실습 1 · 셀 14 ①', '연결: 2부 최적화'],
   'body': ['한 변수의 효과가 다른 변수 값에 따라 커지거나 작아지는 현상을 상호작용이라고 합니다. C3S(강도를 주로 내는 광물)의 SHAP 몫을 C3S 값에 대해 기울기로 재 보면:',
            '<div class="tw"><table class="tb"><tr><th>조건</th><th>C3S 1%p당 몫</th></tr><tr><td>슬래그 5% 이하</td><td class="n">+0.29 MPa</td></tr><tr><td>슬래그 20% 이상</td><td class="n">+0.20 MPa</td></tr></table></div>',
            '슬래그가 클링커를 대신하면 C3S가 실제로 차지하는 몫이 줄어드니, C3S가 높아도 효과가 덜 납니다. 그래서 최적화에서 변수를 「하나씩 따로」 바꾸면 틀린 답이 나옵니다. 여러 변수를 동시에 움직이는 탐색이 필요한 이유입니다.'],
   'talk': [('robo', 'e16', 'C3S 1%p에 0.29 MPa! 슬래그를 넣어도 똑같이 계산하면 됩니다!'), ('fly', 'e09', '슬래그 20%면 0.20이야. 30% 덜 먹혀.')],
   'quiz': [{'q': '상호작용이 있을 때 최적 배합을 찾는 바른 방법은?', 'o': ['변수를 하나씩 따로 최적화', '여러 변수를 동시에 움직여 탐색'], 'a': 1, 'why': '한 변수의 효과가 다른 변수에 따라 달라지기 때문입니다.'}]},

  {'id': 'sec-9-8', 'title': '원료 분석값을 현장 지표로 — 파생 변수', 'tags': ['LSF · SM · AM · 보그 C3S', '실습 1 · 셀 11~13'],
   'body': ['SHAP 결과가 「CaO가 중요」라면 현장은 무엇을 바꿔야 할지 모호합니다. 「LSF가 중요」라면 원료 배합 담당이 바로 조치합니다. 성분 분석값을 엔지니어가 평소 쓰는 지표로 바꿔 AI를 다시 학습시킵니다.',
            '<div class="tw"><table class="tb"><tr><th>지표</th><th>공식</th><th>일반 관리 범위</th><th>이 데이터</th></tr>'
            '<tr><td>LSF 석회포화도</td><td>CaO / (2.8·SiO2 + 1.18·Al2O3 + 0.65·Fe2O3)</td><td>0.92~0.98</td><td>0.909~1.020 (평균 0.956)</td></tr>'
            '<tr><td>SM 실리카율</td><td>SiO2 / (Al2O3 + Fe2O3)</td><td>2.3~2.7</td><td>—</td></tr>'
            '<tr><td>AM 알루미나율</td><td>Al2O3 / Fe2O3 (분모 0.5 이상으로)</td><td>1.3~1.7</td><td>—</td></tr>'
            '<tr><td>C3S (보그)</td><td>4.071·CaO − 7.600·SiO2 − 6.718·Al2O3 − 1.430·Fe2O3 − 2.852·SO3</td><td>—</td><td>추정값</td></tr></table></div>',
            '결과: 맞히는 실력은 거의 같습니다(R² 0.701 → 0.713, RMSE 1.80 → 1.76). 대신 CaO·SiO2로 흩어졌던 몫(각 0.83)이 C3S 하나(0.83)로 모입니다. 파생 변수의 진짜 가치는 정확도가 아니라 <b>설명을 현장 언어로 바꾸는 것</b>입니다.',
            '세 가지 함정을 피합니다. 정보 누설(28일 강도를 잰 뒤에야 아는 값으로 만들지 않기), 중복(C3S와 CaO를 함께 넣으면 몫이 나뉨 — 그래서 CaO·SiO2를 뺌), 숫자 폭주(AM의 분모 Fe2O3가 0에 가까우면 값이 터짐 — 0.5 아래로 자름).'],
   'talk': [('asst', 'e07', '보그 C3S는 「반응이 끝까지 다 됐다」고 가정한 추정값이죠?'), ('doc', 'e10', '맞아요. X선 분석으로 잰 실제 광물량과 다를 수 있습니다.')],
   'widget': ('w9-feat', '<div class="ptitle">비교 · 평균 |SHAP| 상위 6 (MPa)</div><div class="ctrl" id="ft9-bt"></div><div class="cwrap"><svg id="ft9-svg"></svg></div><div class="eq" id="ft9-out" aria-live="polite"></div>'),
   'limit': 'SM·AM의 관리 범위는 일반 참고값이며 공장별 기준을 따릅니다. 이 데이터의 LSF 일부(최대 1.02)는 일반 관리 범위를 벗어납니다.',
   'quiz': [{'q': '파생 변수를 넣었더니 R²가 거의 같다. 그래도 쓰는 이유는?', 'o': ['정확도가 크게 오른다', '설명이 현장에서 바로 조치할 수 있는 말이 된다'], 'a': 1, 'why': 'R² 0.701 → 0.713. 핵심은 해석력입니다.'}]},

  {'id': 'sec-9-9', 'title': '「SHAP은 모델을 설명할 뿐, 공정을 설명하지 않는다」', 'tags': ['중요 ≠ 원인', '상관된 짝 · 교란변수'],
   'body': ['<b>상관된 짝</b> — 분말도와 분쇄 전력(mill_kwh)의 상관은 0.72입니다. 늘 함께 움직이는 두 변수는 공을 나눠 가집니다. 그러나 분말도가 같다면 전력을 더 써도 강도는 그대로입니다. 진짜 손잡이는 분말도이고, 전력은 그 과정에서 생기는 비용입니다.',
            '<b>교란변수</b> — 가마 온도와 강도의 상관은 −0.25, SHAP 기울기는 10°C당 −0.98 MPa. 데이터는 「저온이 좋다」고 말합니다. 사연은 이렇습니다. 원료가 나쁜 날 운전원은 온도를 올려 보상하고, 그날 강도는 원래부터 낮습니다. 원료 품질 q는 데이터에 없으니 AI는 볼 수 없습니다. 이 그래프만 믿고 온도를 내리면 원료가 나쁜 날 강도가 미달합니다.',
            '증거 하나: 가마 온도와 유리석회의 상관은 −0.41입니다. 온도가 높은 배치일수록 반응이 잘 됐는데도(유리석회 낮음) 강도는 낮게 나왔다 — 온도 말고 다른 무언가가 강도를 끌어내렸다는 흔적입니다.'],
   'talk': [('robo', 'e19', 'SHAP이 온도를 내리라고 합니다! 연료비도 아끼고 일석이조!'), ('fly', 'e03', '물리적으로는 온도가 높을수록 반응이 잘 돼. 데이터에 없는 원인은 SHAP에도 안 보여.'), ('doc', 'e10', '회귀계수(−0.116/°C)와 SHAP(−0.98/10°C)은 크기는 달라도 방향이 같습니다. 둘 다 같은 교란을 반영한 거예요.')],
   'widget': ('w9-conf', '<div class="ptitle">산점도 · 가마 온도 vs 강도, 색 = 유리석회 (표본 300배치)</div><div class="cwrap"><svg id="cn9-svg"></svg></div><div class="eq" id="cn9-out" aria-live="polite"></div>'),
   'limit': '원료 품질 q는 make_data.py 안에만 있고 CSV에는 없습니다. 실제 공장에서도 「측정하지 않은 원인」은 늘 있습니다.',
   'quiz': [{'q': '분쇄 전력이 SHAP 상위에 양(+)으로 나왔다. 처방은?', 'o': ['전력을 더 쓴다', '분말도를 손잡이로, 전력은 비용 항목으로'], 'a': 1, 'why': '분말도가 같으면 전력을 더 써도 강도는 그대로입니다.'}]},

  {'id': 'sec-9-10', 'title': '확인 카드 A — 바꿔도 되는 변수만 2부로', 'tags': ['다섯 질문', '판정: 채택 · 보류 · 제외'],
   'body': ['SHAP 상위 변수마다 다섯 질문을 채웁니다. ① 공정 원리로 방향이 설명되나 ② 운전원이 직접 조절할 수 있나 ③ 상관된 짝이 있나, 있다면 진짜 손잡이는 ④ 의심되는 교란(원료·계절·설비 상태)은 ⑤ 학습 데이터 범위 안에서만 바꿀 것인가, 시험 배치 계획은.',
            '<div class="tw"><table class="tb"><tr><th>변수</th><th>① 원리</th><th>② 조절</th><th>③ 짝</th><th>④ 교란</th><th>⑤ 범위</th><th>판정</th></tr>'
            '<tr><td>blaine</td><td>✓</td><td>✓</td><td>△ mill_kwh</td><td>✓</td><td>✓</td><td><b>채택</b></td></tr>'
            '<tr><td>slag</td><td>✓</td><td>✓</td><td>✓</td><td>△</td><td>✓</td><td><b>채택</b></td></tr>'
            '<tr><td>clinker</td><td>✓</td><td>✓</td><td>△ 합 = 1</td><td>✓</td><td>✓</td><td><b>채택</b></td></tr>'
            '<tr><td>C3S</td><td>✓</td><td>△ 간접</td><td>✓</td><td>△</td><td>✓</td><td>보류</td></tr>'
            '<tr><td>mill_kwh</td><td>✕ 결과 변수</td><td>✓</td><td>✕</td><td>✓</td><td>✓</td><td>제외 (원가 항목)</td></tr>'
            '<tr><td>kiln_temp</td><td>△</td><td>✓</td><td>✓</td><td>✕ 원료 교란</td><td>△</td><td>보류</td></tr></table></div>',
            '2부로 넘기는 것 — 결정변수: clinker · slag · gypsum · limestone · blaine / 원가 항목: mill_kwh / 보류: kiln_temp, C3S.'],
   'talk': [('sia', 'e07', '판정을 직접 눌러 보고, 강의의 판정과 비교해 보세요.'), ('moa', 'e12', '보류는 실패가 아니에요. 「지켜보기만 한다」는 결정이에요.')],
   'widget': ('w9-card', '<div class="ptitle">직접 판정 · 확인 카드 A (여러분 공장이라면?)</div><div id="cd9"></div><div class="ctrl"><button class="bt primary" id="cd9-go" type="button">강의 판정과 비교</button></div><div class="eq" id="cd9-out" aria-live="polite"></div>'),
   'limit': '판정은 강의 예시입니다. Colab 종합 지침서판은 C3S·free_CaO를 채택으로 둡니다 — 공장마다, 손잡이가 무엇이냐에 따라 달라질 수 있습니다.',
   'quiz': [{'q': 'kiln_temp를 「보류」로 둔 가장 큰 이유는?', 'o': ['조절할 수 없어서', '원료 품질이라는 교란이 의심돼서'], 'a': 1, 'why': '④ 교란 항목이 ✕입니다.'}]},

  {'id': 'sec-9-11', 'title': '시멘트 1톤의 원가를 식으로 — 기준 배합 58,400원', 'tags': ['2부 · 목적함수', '가상 단가표'],
   'fx': {'q': 'C(x) = Σ(단가 × 배합비) + 전력단가 × 분쇄전력 — 시그마가 나오면 멈칫해요.',
          'school': '곱하고 더하기 (초등 수학)',
          'eq': '원가 = <b>Σ</b>(단가<sub>i</sub> × 배합비<sub>i</sub>) + 150 × kWh(blaine, slag)',
          'rows': [('Σ (시그마)', '「모두 더하라」는 기호'), ('kWh/t', '40 + 0.012 × (blaine − 3,600) + 30 × (slag − 0.10) (가상 근사식)'), ('단위', '모든 항을 원/톤 시멘트로')],
          'calc': '클링커 0.80 × 60,000 = 48,000 · 석고 0.05 × 30,000 = 1,500 · 석회석 0.05 × 8,000 = 400 · 슬래그 0.10 × 25,000 = 2,500 → 재료비 52,400. 전력 40 kWh × 150 = 6,000. 합계 58,400원/t.',
          'comment': '분말도를 올리면 전력 항이, 슬래그를 늘리면 재료비가 움직이는구나!'},
   'body': ['최적화 문제는 세 줄로 정의됩니다. <b>결정변수</b> x — 우리가 바꿀 수 있는 것(배합 비율, 분말도). <b>목적함수</b> C(x) — 줄이고 싶은 것(원/톤). <b>제약조건</b> — 반드시 지킬 것(강도, 규격, 설비 범위).',
            'minimize C(x) subject to f̂(x) ≥ 목표 + 마진, 석고 0.03~0.06, SO3 ≤ 3.5%, 각 변수는 데이터 범위 안. 여기서 f̂(x)(에프 햇)는 AI 강도 예측 모델입니다 — 예측 모델이 최적화의 부품으로 들어갑니다.',
            '퀴즈: 클링커 0.70, 슬래그 0.20이면? 재료비 48,900 + 전력 43 kWh × 150 = 6,450 → 55,350원/t, 3,050원 절감. 그런데 모델 예측 강도는 44.1 MPa로 목표 45.4에 못 미칩니다(기준 배합은 45.1). <b>원가만 보고 고르면 안 되는 이유</b>입니다.'],
   'talk': [('robo', 'e19', '슬래그 20%로 3,050원 절감! 결재 올리겠습니다!'), ('fly', 'e09', '강도는? 44.1이면 미달이야.')],
   'widget': ('w9-cost', '<div class="ptitle">계산기 · 슬래그와 분말도를 바꾸면 (석회석 0.05 · 석고 0.05 고정, 클링커 = 나머지)</div><div class="ctrl"><div class="group"><span class="glabel">슬래그</span><input type="range" min="0" max="10" value="4" id="cs9-s"><span class="val" id="cs9-sv"></span></div><div class="group"><span class="glabel">분말도</span><input type="range" min="0" max="10" value="4" id="cs9-b"><span class="val" id="cs9-bv"></span></div></div><div class="kpis" id="cs9-k"></div><div class="eq" id="cs9-out" aria-live="polite"></div>'),
   'limit': '강도는 9.8의 파생 변수 모델로 미리 계산한 값입니다(성분·가마 조건은 최근 300배치 평균으로 고정). 단가와 분쇄 전력식은 가상값입니다.',
   'quiz': [{'q': '클링커 0.70 · 슬래그 0.20 배합의 원가는?', 'o': ['58,400원', '55,350원', '48,900원'], 'a': 1, 'why': '재료 48,900 + 전력 6,450 = 55,350원/t.'}]},

  {'id': 'sec-9-12', 'title': '목표 「딱 맞춤」은 절반 실패 — 안전 마진과 외삽', 'tags': ['불확실성', '마진 = 1.65 × RMSE'],
   'body': ['AI 예측은 평균 1.76 MPa쯤 틀립니다. 예측이 정확히 42.5면 실제가 미달할 확률은 약 50%입니다. 그래서 여유분을 둡니다 — <b>m = 1.65 × RMSE = 1.65 × 1.76 ≈ 2.9 MPa</b>. 1.65는 종 모양 분포에서 아래쪽 5%를 잘라내는 배수입니다. AI 예측 목표는 42.5 + 2.9 = 45.4 MPa가 됩니다.',
            '주의할 점 하나: 탐색은 예측이 「좋게 틀린」 배합을 골라내는 경향이 있습니다. 수천 개 중 가장 싼 것을 고르면, 그중에는 운 좋게 높게 예측된 배합이 섞이기 쉽습니다. 마진 없이 돌리지 않습니다.',
            '<b>외삽</b> — AI는 배운 적 없는 곳에서 자신 있게 틀립니다. 그래서 결정변수의 범위를 데이터가 있는 구간으로 묶습니다: clinker 0.65~0.95 · slag 0~0.25 · limestone 0~0.05 · gypsum 0.03~0.06 · blaine 3,200~4,200.'],
   'talk': [('asst', 'e04', '1.65를 곱하는 이유가 「미달 확률 5%」라는 거죠?'), ('doc', 'e10', '네. 더 깐깐하면 1.96(2.5%), 덜 깐깐하면 1.28(10%)을 씁니다. 그 선택은 사람 몫입니다.')],
   'widget': ('w9-margin', '<div class="ptitle">실험 · 마진 배수를 바꾸면 (목표 42.5 MPa, RMSE 1.76)</div><div class="ctrl" id="mg9-bt"></div><div class="eq" id="mg9-out" aria-live="polite"></div>'),
   'limit': '정규분포 가정 아래의 근사입니다. 오차가 한쪽으로 치우치면 분위수 회귀처럼 「나쁘게 나와도 이 정도」를 직접 예측하는 방법을 씁니다.',
   'quiz': [{'q': '마진 없이 예측 강도 42.5에 딱 맞춘 배합이 실제로 미달할 확률은?', 'o': ['약 5%', '약 50%', '0%'], 'a': 1, 'why': '예측이 평균이므로 절반은 아래로 나옵니다.'}]},

  {'id': 'sec-9-13', 'title': '어떻게 찾나 — 울타리를 친 차분 진화', 'tags': ['탐색 방법 비교', '제약: 벌금 vs 울타리'],
   'body': ['<div class="tw"><table class="tb"><tr><th>방법</th><th>원리</th><th>트리 모델에</th></tr>'
            '<tr><td>그리드 탐색</td><td>바둑판처럼 일정 간격의 모든 조합 계산</td><td>○ 변수 2~3개, 감 잡기용</td></tr>'
            '<tr><td>SLSQP (경사)</td><td>산을 내려가듯 기울기를 따라 이동</td><td>△ 트리 예측은 계단 모양이라 기울기가 없다</td></tr>'
            '<tr><td><b>차분 진화</b></td><td>후보 여러 개를 섞고 고쳐 세대를 거듭</td><td>◎ 오늘 실습</td></tr>'
            '<tr><td>베이지안 최적화</td><td>지금까지 결과로 유망한 곳부터 시험</td><td>◎ 한 번 계산이 오래 걸릴 때</td></tr></table></div>',
            '제약을 다루는 방식도 둘입니다. <b>벌금(페널티)</b>은 목표 미달에 원가 벌점을 더합니다 — 벌금이 작으면 미달 배합이 답으로 나옵니다. <b>울타리(하드 제약)</b>는 어기는 배합을 후보에서 아예 뺍니다 — 실습은 울타리(NonlinearConstraint) 방식이고, 결과를 다시 한 번 확인합니다.',
            '석고는 「1 − 나머지 합」으로 자동 계산하므로 합 = 1 조건이 저절로 지켜집니다. 그래서 x = [clinker, slag, limestone, blaine] 네 개만 탐색합니다.'],
   'code': [('PRICE = dict(clinker=60000, slag=25000, limestone=8000, gypsum=30000)', '가상 단가표 — 숫자만 바꾸면 된다'),
            ('def unpack(x): c, s, l, b = x; return c, s, l, 1 - c - s - l, b', '석고 = 1 − 나머지'),
            ('MARGIN = round(1.65 * RMSE, 1)', '1.65 × 1.76 → 2.9'),
            ('NonlinearConstraint(pred_strength, TARGET + MARGIN, np.inf)', '예측 강도 ≥ 45.4 (울타리)'),
            ('differential_evolution(cost, bounds, constraints=cons, seed=0, maxiter=200, popsize=15, polish=False)', '탐색 실행 · 시나리오 3개 약 10~20초')],
   'talk': [('robo', 'e07', '조합을 전부 다 계산하면 되잖아요?'), ('fly', 'e10', '변수 넷에 간격을 촘촘히 하면 수백만 개야. 차분 진화는 그중 1만여 개만 보고 찾아.')],
   'quiz': [{'q': '트리 모델 예측을 쓰는 최적화에 경사 기반(SLSQP)이 잘 안 맞는 이유는?', 'o': ['너무 빨라서', '예측이 계단 모양이라 기울기가 없어서'], 'a': 1, 'why': '트리 예측은 구간마다 값이 같아 기울기가 0입니다.'}]},

  {'id': 'sec-9-14', 'title': '같은 AI, 다른 단가, 다른 답 — 시나리오와 파레토 경계', 'tags': ['실습 2 · 셀 18~20', '실제 실행 결과'],
   'body': ['슬래그 단가만 25,000 · 45,000 · 60,000원으로 바꿔 다시 물었습니다. 슬래그가 싸면 AI는 슬래그를 거의 상한(24.5%)까지 넣고, 비싸지면 아예 빼고(0%) 클링커를 늘립니다. 최적화 결과는 「정답」이 아니라 <b>「현재 단가에서의 답」</b>입니다.',
            '목표 강도를 43~49 MPa로 바꿔 가며 최소 원가를 구하면 파레토 경계가 나옵니다. 강도를 1 MPa 더 올릴 때 평균 1,436원/t이 더 들고, 46 MPa를 넘으면 곡선이 가팔라집니다(46 → 47에서 3,134원). 목표를 조금만 낮게 잡아도 원가를 크게 아낍니다.'],
   'talk': [('robo', 'e14', '슬래그 단가 하나에 답이 완전히 바뀌다니…'), ('doc', 'e16', '그래서 단가가 바뀌면 다시 돌립니다. 계산표를 만들어 두는 게 오늘의 산출물이에요.')],
   'widget': ('w9-scen', '<div class="ptitle">시나리오 · 슬래그 단가별 최적 배합 / 파레토 경계</div><div class="ctrl" id="sc9-bt"></div><div class="tw" id="sc9-tb"></div><div class="cwrap"><svg id="sc9-svg"></svg></div><div class="eq" id="sc9-out" aria-live="polite"></div>'),
   'limit': '세 시나리오 모두 결정변수가 데이터 범위 안입니다(clinker 0.634~0.96, slag 0~0.25, blaine 3,150~4,300). 슬래그 25,000원 해는 blaine 4,123으로 상한(4,200) 가까이 있어 시험 배치 확인이 특히 필요합니다.',
   'quiz': [{'q': '슬래그 단가가 60,000원이면 AI가 고른 슬래그 비율은?', 'o': ['24.5%', '17.3%', '0%'], 'a': 2, 'why': '비싸지면 슬래그를 빼고 클링커 0.89로 갑니다.'}]},

  {'id': 'sec-9-15', 'title': '최적해는 가설이다 — 검증과 회귀·AI 다시 보기', 'tags': ['현장 검증 다섯 단계', '발견: 선형회귀가 이긴다?'],
   'body': ['AI가 찾은 배합은 「제안」입니다. ① 제약 재확인(예측 강도 ≥ 목표 + 마진, SO3·MgO 규격) ② 범위 확인(결정변수가 학습 데이터 안) ③ 확인 카드 A 재점검(바꾼 변수가 모두 채택 변수인가) ④ 흔들림 점검(단가 ±10%, 분말도 ±200에 답이 크게 바뀌나) ⑤ 시험 배치(1~2톤 생산 → 28일 실측 → 모델과 마진 다시 맞추기).',
            '<b>다시 계산하다 발견한 것</b> — 별지는 「XGBoost R² 0.71, 회귀의 1.5배」라고 비교했습니다. 이는 <b>변수 4개</b> 회귀(0.45)와의 비교입니다. 같은 80/20 나누기에서 <b>변수 16개를 모두 넣은 선형회귀</b>는 시험 R² 0.737로 XGBoost(0.701)보다 오히려 높았습니다. 랜덤 포레스트는 학습 0.949, 시험 0.626으로 과적합이 컸습니다.',
            '이 데이터는 강도식 대부분이 직선 합으로 만들어져 있어 선형회귀가 잘 맞습니다(분말도 포화·슬래그×C3S 상호작용만 굽어 있음). 교훈은 「AI가 항상 이긴다」가 아니라 <b>「복잡한 모델은 단순한 기준선을 이겨야 쓴다」</b>입니다. 그래도 SHAP이 보여 준 포화·상호작용, 그리고 2부의 원가 탐색은 그대로 유효합니다.'],
   'talk': [('robo', 'e14', '선형회귀가… 이겼다고요?'), ('fly', 'e10', '그래서 기준선부터 세우는 거야. 별지의 첫 문장이 그 얘기였어.'), ('doc', 'e08', '「All models are wrong, but some are useful.」 둘 다 도구이고, 판단은 사람 몫입니다.')],
   'widget': ('w9-cmp', '<div class="ptitle">비교 · 같은 80/20 나누기, 시험 R²와 학습 R²</div><div class="cwrap"><svg id="cm9-svg"></svg></div><div class="tw" id="cm9-tb"></div>'),
   'explain': ['선형회귀·랜덤 포레스트 비교는 Colab 회귀 코드(파일 업로드 → 80/20 → 표준화 → 두 모델 → 중요도 → 결과 파일 저장)를 그대로 돌린 값입니다. 그 코드의 「특성 중요도 1위 blaine(0.148)」은 랜덤 포레스트의 Gain 방식 중요도라 SHAP 순위와 다릅니다(9.4).',
               'Colab에서 해 보기: <a href="../../data/cement_batches.csv">cement_batches.csv</a> · <a href="../../data/cement_quality_analysis_colab.ipynb">기초 분석 노트북(.ipynb)</a> · 데이터 만들기 <a href="../../analysis/w09_cement.py">이 페이지 숫자를 낸 스크립트</a>'],
   'limit': '학습 R²와 시험 R²의 차이로 과적합을 봅니다. 400배치 한 번 나누기라 0.01~0.02 차이는 나누는 방법에 따라 뒤집힐 수 있습니다.',
   'quiz': [{'q': '복잡한 AI 모델을 쓰기 전 가장 먼저 할 일은?', 'o': ['하이퍼파라미터 조정', '단순한 기준선(회귀)의 성능 확인'], 'a': 1, 'why': '기준선을 이기지 못하면 복잡함을 정당화할 수 없습니다.'}]},
 ],
 'duel': {
   'q': '목표 42.5 MPa, 어떤 배합으로 만들까?',
   'intro': [('doc', 'e07', '주판봇은 「가장 강한 배합」, 초파리 연구원은 「목표 + 마진을 지키는 가장 싼 배합」을 고릅니다. 둘 다 같은 AI 예측과 같은 단가표를 씁니다.'), ('sia', 'e12', '시작!')],
   'fly': '원가를 가장 작게. 단, 예측 강도 ≥ 45.4(목표 42.5 + 마진 2.9).',
   'robo': '강도를 가장 크게! 클링커 많이, 분말도 높게!',
   'widget': 'w9-duel',
   'panel': '<div class="ptitle">대결 · 슬래그 0~25% × 분말도 3,200~4,200 격자 121개 (석회석·석고 0.05 고정)</div><div class="ctrl" id="du9-bt"></div><div class="kpis" id="du9-k"></div>',
   'verdict': '단가를 고르면 판정이 나옵니다.',
   'after': [('x1', 'e01', '(짝짝)'), ('x2', 'e16', '(끄덕)'), ('x3', 'e01', '(삐빅!)')],
 },
 'summary': {
   'head': ['단계', '오늘 한 일', '이 데이터의 결과 (다시 계산한 값)'],
   'rows': [['기준선', '회귀분석 · R² · p값', '분말도만 R² 0.119 · 네 변수 0.450 · kiln_temp −0.116/°C (방향 ⚠) · Fe2O3 p 0.20'],
            ['AI의 이유', 'SHAP 워터폴·비스웜·의존도', 'R² 0.701 · 기준값 45.97 · 분말도 3,800 포화 · C3S 0.29 → 0.20'],
            ['파생 변수', 'LSF·SM·AM·보그', 'R² 0.713 · CaO·SiO2의 몫이 C3S(0.83)로 모임'],
            ['걸러내기', '상관된 짝 · 교란 · 카드 A', 'blaine–mill 0.72 · 온도–강도 −0.25 · 채택 blaine·slag·clinker'],
            ['처방', '원가식 · 마진 · 차분 진화', '기준 58,400원 · 마진 2.9 · 25,000원 시나리오 54,791원 · 1 MPa당 1,436원'],
            ['검증', '회귀 vs AI', '16변수 선형회귀 시험 R² 0.737 &gt; XGBoost 0.701 &gt; 랜덤 포레스트 0.626']],
   'limits': ['시멘트 데이터·단가·분쇄 전력식은 모두 교육용 가상값입니다.',
              'SHAP은 모델의 설명이지 공정의 원인 증명이 아닙니다. 원료 품질처럼 데이터에 없는 원인은 보이지 않습니다.',
              '최적 배합은 시험 배치로 확인하기 전까지 가설입니다.'],
 },
 'outro': [('doc', 'e16', '오늘의 한 줄 — 가장 좋은 배합은 가장 강한 배합이 아니라, 필요한 만큼 강하고 가장 싸게 만드는 배합입니다.'),
           ('asst', 'e01', '실습 리포트에 시나리오·파레토·회귀 비교를 모두 정리해 뒀어요.'),
           ('fly', 'e10', '다음 주는 기어야. 판정·수명을 예측하고, 그 숫자로 발주 원가와 납기를 계산해.'),
           ('robo', 'e12', '이번엔 단가부터 확인하겠습니다!')],
 'sources': [('강의 자료', '스마트 제조 6주차 교안 「무엇이 강도를 정하고, 얼마에 만들 것인가」(1부 SHAP · 2부 최적화) · 별지 「강도를 숫자로 설명하기」(OLS 회귀분석)'),
             ('실습 지침서', '6주차 실습 지침서(Google Colab) · 종합 실습 지침서(Colab, 셀 1~26) · 시멘트 데이터 기초 분석 노트북 · Colab 회귀 코드(업로드·80/20·결과 파일 저장)'),
             ('수업 데이터', 'cement_batches.csv (2,000행 × 18열, make_data.py 시드 2로 만든 교육용 가상 데이터)'),
             ('계산', 'analysis/w09_cement.py — xgboost 3.4.1 · shap 0.54.1 · scipy 1.18.1 · statsmodels 0.15.0 (지침서 테스트 환경과 같음)'),
             ('방법 참고', 'S. M. Lundberg &amp; S.-I. Lee, "A Unified Approach to Interpreting Model Predictions", NeurIPS 2017 · R. Storn &amp; K. Price, "Differential Evolution", J. Global Optimization, 1997'),
             ('3D 캐릭터', 'fruitfly-lab-expressions · chars3d/lab3d.js v1.0')],
 'notes': '단가표(클링커 60,000 · 슬래그 25,000 · 석회석 8,000 · 석고 30,000원/t, 전력 150원/kWh), 분쇄 전력 근사식, LSF·SM·AM 관리 범위, KS 42.5 MPa는 예시·참고값입니다. 회귀계수·SHAP·최적 배합·파레토는 수업 데이터로 다시 계산한 값입니다. 별지의 「XGBoost는 회귀의 1.5배」는 네 변수 회귀와의 비교이며, 16변수 선형회귀와 비교한 값은 9.15에 따로 적었습니다.',
 'practice': ('practice.html', '강도 1 MPa의 값은 얼마인가'),
}

_JS = r'''
var P9=D9;
function sc(v){return v<0?'#f0604d':'#2bb3a8';}
function sayV(mood,h){var v=document.getElementById('verdict');if(v)v.innerHTML=K.say('doc',mood,h);}
W['w9-data']=function(b){var cols=[['batch_id','배치 번호','—'],['CaO·SiO2·Al2O3·Fe2O3·MgO·SO3','클링커 성분(%)','△ 원료 배합으로 간접'],['free_CaO','가마에서 반응 못 한 석회(%)','△ 굽는 조건으로 간접'],['clinker·gypsum·limestone·slag·flyash','구성 비율(합 = 1)','○'],['blaine','분말도(cm²/g)','○'],['mill_kwh','분쇄 전력(kWh/t)','○ 단, 분말도의 결과'],['kiln_temp · o2_pct','가마 온도(°C) · 산소(%)','○'],['<b>strength_28d</b>','<b>28일 압축강도(MPa) — 맞힐 값</b>','—']];
 b.querySelector('#dt9').innerHTML=K.table(['컬럼','뜻','직접 조절'],cols);var d=P9.desc;b.querySelector('#dt9-out').innerHTML='강도 평균 <b>'+d.mean+'</b> · 표준편차 '+d.std+' · 최소 '+d.min+' · 최대 '+d.max+' MPa (n='+P9.n.toLocaleString()+') · XGBoost 시험 R² <b>'+P9.xgb.r2+'</b>, RMSE <b>'+P9.xgb.rmse+' MPa</b>';};
W['w9-ols']=function(b){var c=P9.ols1.coef,pts=P9.sc.map(function(r){return [r[0],r[3],'#82b8ff']});K.scatter(b.querySelector('#ol9-svg'),{pts:pts,xr:[3100,4350],yr:[34,58],xl:'blaine (cm²/g)',yl:'strength_28d (MPa)',lines:[{p:[[3150,c.const+c.blaine*3150],[4300,c.const+c.blaine*4300]],c:'#f1b646'}],fx:function(v){return Math.round(v)}});
 b.querySelector('#ol9-out').innerHTML='강도 = <b>'+K.f(c.const,1)+'</b> + <b>'+K.f(c.blaine,4)+'</b> × blaine · R² = <b>'+P9.ols1.r2+'</b> · 100 cm²/g당 +'+K.f(c.blaine*100,2)+' MPa';};
W['w9-coef']=function(b){var c=P9.ols4.coef;K.hbars(b.querySelector('#cf9-svg'),[['blaine +100',c.blaine*100,'#2bb3a8'],['slag +1%p',c.slag*.01,'#f0604d'],['free_CaO +1%p',c.free_CaO,'#f0604d'],['kiln_temp +10°C ⚠',c.kiln_temp*10,'#f1b646']],{zero:true,fmt:function(v){return (v>0?'+':'')+K.f(v,2)+' MPa'},L:140});};
W['w9-wf']=function(b){var it=P9.wf.items,top=it.slice(0,6),rest=it.slice(6).reduce(function(a,x){return a+x[1]},0),base=P9.base,svg=b.querySelector('#wf9-svg'),rows=[['기준값',base,0,'#6b6f86']],cur=base;top.forEach(function(x){rows.push([x[0]+' = '+K.f(x[2],x[2]<2?3:(x[2]<100?2:0)),x[1],cur,sc(x[1])]);cur+=x[1];});rows.push(['나머지 '+(it.length-6)+'개',rest,cur,sc(rest)]);cur+=rest;rows.push(['예측',cur,0,'#f1b646']);
 svg.innerHTML='';var W=640,rh=26,L=170,R=50,H=rows.length*rh+14,lo=40,hi=48;svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.setAttribute('class','chart');var X=function(v){return L+(W-L-R)*(v-lo)/(hi-lo)};
 rows.forEach(function(r,i){var y=6+i*rh,a,c;if(i==0||i==rows.length-1){a=X(lo);c=X(r[1]);}else{a=X(Math.min(r[2],r[2]+r[1]));c=X(Math.max(r[2],r[2]+r[1]));}K.el('text',{x:L-8,y:y+rh*.62,'text-anchor':'end'},svg).textContent=r[0];K.el('rect',{x:a,y:y+3,width:Math.max(2,c-a),height:rh-8,rx:3,fill:r[3]},svg);K.el('text',{x:c+4,y:y+rh*.62,style:'fill:#eceaf3'},svg).textContent=(i==0||i==rows.length-1)?K.f(r[1],2):(r[1]>0?'+':'')+K.f(r[1],2);});
 b.querySelector('#wf9-out').innerHTML='기준값 '+base+' + 몫의 합 '+K.f(cur-base,2)+' = <b>'+K.f(cur,2)+' MPa</b> (모델 출력 '+P9.wf.pred+') · 덧셈 검산 최대 차이 '+P9.addcheck.toExponential(1);};
W['w9-bee']=function(b){var svg=b.querySelector('#be9-svg'),o=b.querySelector('#be9-out');K.btns(b.querySelector('#be9-bt'),['비스웜','분말도 의존도'],function(i){if(i==0){var ks=Object.keys(P9.bee);svg.innerHTML='';var W=640,rh=30,L=110,R=16,H=ks.length*rh+30;svg.setAttribute('viewBox','0 0 '+W+' '+H);svg.setAttribute('class','chart');var X=function(v){return L+(W-L-R)*(v+4)/8};K.el('line',{x1:X(0),x2:X(0),y1:4,y2:H-24,stroke:'#6b6f86'},svg);[-4,-2,0,2,4].forEach(function(v){K.el('text',{x:X(v),y:H-8,'text-anchor':'middle'},svg).textContent=v;});
  var R2=rng(9);ks.forEach(function(k,j){var y=14+j*rh;K.el('text',{x:L-8,y:y+4,'text-anchor':'end'},svg).textContent=k;P9.bee[k].forEach(function(p){var q=p[1],col='rgb('+Math.round(60+190*q)+','+Math.round(110-40*q)+','+Math.round(230-190*q)+')';K.el('circle',{cx:X(Math.max(-4,Math.min(4,p[0]))),cy:y+(R2()-.5)*16,r:2.4,fill:col,'fill-opacity':.8},svg);});});
  o.innerHTML='위에서부터 평균 |SHAP|가 큰 순서 · 빨강 = 값이 큼, 파랑 = 값이 작음 · kiln_temp는 빨강(고온)이 왼쪽(−)에 몰려 있다 — 9.9의 교란 신호';}
  else{K.scatter(svg,{pts:P9.dep_blaine.map(function(p){return [p[0],p[1],'#2bb3a8']}),xr:[3150,4300],yr:[-3,2],xl:'blaine (cm²/g)',yl:'blaine의 SHAP 몫 (MPa)',vl:[3800],hl:[0],fx:function(v){return Math.round(v)}});o.innerHTML='3,800 cm²/g(빨간 점선)까지는 몫이 오르고, 그 뒤로는 거의 평평 — <b>포화</b>. 직선 회귀(+0.5 MPa/100)는 이 꺾임을 못 잡습니다.';}});};
W['w9-feat']=function(b){var svg=b.querySelector('#ft9-svg'),o=b.querySelector('#ft9-out');function top(m,hl){return Object.keys(m).slice(0,6).map(function(k){return [k,m[k],hl.indexOf(k)>=0?'#f1b646':'#2bb3a8']});}
 K.btns(b.querySelector('#ft9-bt'),['전: 원래 산화물','후: 파생 변수'],function(i){K.hbars(svg,i?top(P9.imp2,['C3S']):top(P9.imp1,['CaO','SiO2']),{max:1,fmt:function(v){return K.f(v,2)}});o.innerHTML=i?'파생 변수 모델 · R² <b>'+P9.xgb2.r2+'</b>, RMSE '+P9.xgb2.rmse+' MPa — CaO·SiO2가 빠지고 <b>C3S 0.83</b> 하나로 모임':'원래 모델 · R² <b>'+P9.xgb.r2+'</b>, RMSE '+P9.xgb.rmse+' MPa — CaO 0.83 · SiO2 0.83이 따로따로';});};
W['w9-conf']=function(b){var pts=P9.sc.map(function(r){var q=Math.min(1,Math.max(0,(r[2]-.6)/1.4));return [r[1],r[3],'rgb('+Math.round(70+180*q)+','+Math.round(200-120*q)+','+Math.round(120-60*q)+')','free CaO '+r[2]]});
 var xs=P9.sc.map(function(r){return r[1]}),ys=P9.sc.map(function(r){return r[3]}),n=xs.length,mx=xs.reduce(function(a,c){return a+c},0)/n,my=ys.reduce(function(a,c){return a+c},0)/n,sxy=0,sxx=0;for(var i=0;i<n;i++){sxy+=(xs[i]-mx)*(ys[i]-my);sxx+=(xs[i]-mx)*(xs[i]-mx);}var sl=sxy/sxx;
 K.scatter(b.querySelector('#cn9-svg'),{pts:pts,xr:[1405,1495],yr:[34,58],xl:'kiln_temp (°C)',yl:'strength_28d (MPa)',lines:[{p:[[1410,my+sl*(1410-mx)],[1490,my+sl*(1490-mx)]],c:'#f0604d',dash:'6 4'}],fx:function(v){return Math.round(v)}});
 b.querySelector('#cn9-out').innerHTML='점선 = 표본의 직선(10°C당 '+K.f(sl*10,2)+' MPa) · 전체 상관 온도–강도 <b>'+P9.temp_corr+'</b> · 온도–유리석회 <b>'+P9.corr_temp_fcao+'</b> · SHAP 기울기 <b>'+P9.temp_shap_slope+' MPa/10°C</b> · 초록 = 유리석회 낮음(반응 잘 됨), 빨강 = 높음';};
W['w9-card']=function(b){var V=['blaine','slag','clinker','C3S','mill_kwh','kiln_temp'],ANS=[0,0,0,1,2,1],L=['채택','보류','제외'],pick=V.map(function(){return -1});
 b.querySelector('#cd9').innerHTML=V.map(function(v,i){return '<div class="ctrl" data-i="'+i+'"><span class="glabel" style="min-width:90px">'+v+'</span>'+L.map(function(l,j){return '<button class="bt" type="button" data-j="'+j+'">'+l+'</button>'}).join('')+'</div>'}).join('');
 Array.prototype.forEach.call(b.querySelectorAll('#cd9 .ctrl'),function(c){var i=+c.dataset.i;Array.prototype.forEach.call(c.querySelectorAll('.bt'),function(x){x.onclick=function(){pick[i]=+x.dataset.j;K.pick(c,pick[i]);};});});
 b.querySelector('#cd9-go').onclick=function(){var ok=0,diff=[];V.forEach(function(v,i){if(pick[i]==ANS[i])ok++;else diff.push(v+' (강의: '+L[ANS[i]]+(pick[i]<0?'':', 내 판정: '+L[pick[i]])+')');});b.querySelector('#cd9-out').innerHTML='강의 판정과 <b>'+ok+' / 6</b> 일치'+(diff.length?' · 다른 곳: '+diff.join(' · ')+' — 다르면 그 근거를 한 줄로 적어 보세요.':' — 다섯 질문을 잘 적용했습니다.');};};
W['w9-cost']=function(b){var S=b.querySelector('#cs9-s'),Bn=b.querySelector('#cs9-b');function f(){var i=+S.value,j=+Bn.value,s=i*.025,bl=3200+j*100,g=P9.grid[i][j],c=.9-s,kwh=40+.012*(bl-3600)+30*(s-.1),ok=g[0]>=P9.goal;
 b.querySelector('#cs9-sv').textContent=K.f(s*100,1)+'%';b.querySelector('#cs9-bv').textContent=bl.toLocaleString();
 b.querySelector('#cs9-k').innerHTML='<div class="kpi m"><b>'+K.w(g[1])+'원</b><span>1톤 원가 (기준 58,400)</span></div><div class="kpi '+(ok?'g':'r')+'"><b>'+K.f(g[0],1)+' MPa</b><span>예측 강도 (목표 + 마진 '+P9.goal+')</span></div><div class="kpi a"><b>'+K.f(kwh,1)+' kWh</b><span>분쇄 전력 / t</span></div>';
 b.querySelector('#cs9-out').innerHTML='클링커 '+K.f(c,3)+' · 슬래그 '+K.f(s,3)+' · 석회석 0.05 · 석고 0.05 · 분말도 '+bl+' → 재료 '+K.w(c*60000+s*25000+400+1500)+' + 전력 '+K.w(150*kwh)+' = <b>'+K.w(g[1])+'원</b> · '+(ok?'<b style="color:var(--g,#5ee39c)">강도 제약 통과</b>':'<b style="color:#f0604d">강도 미달 — 제약 위반</b>');}S.oninput=f;Bn.oninput=f;f();};
W['w9-margin']=function(b){var M=[[0,'0 (마진 없음)',50],[1.28,'1.28',10],[1.65,'1.65 (강의)',5],[1.96,'1.96',2.5]],o=b.querySelector('#mg9-out'),par=P9.pareto;function cost(t){for(var i=0;i<par.length-1;i++)if(t<=par[i+1][0])return par[i][1]+(par[i+1][1]-par[i][1])*(t-par[i][0]);return par[par.length-1][1];}
 K.btns(b.querySelector('#mg9-bt'),M.map(function(m){return '× '+m[1]}),function(i){var m=Math.round(M[i][0]*1.76*10)/10,t=42.5+m;o.innerHTML='마진 '+K.f(m,1)+' MPa → AI 예측 목표 <b>'+K.f(t,1)+' MPa</b> · 실제 미달 확률 약 <b>'+M[i][2]+'%</b>'+(t>=43?' · 최소 원가(슬래그 25,000원, 파레토 보간) 약 <b>'+K.w(cost(t))+'원/t</b>':' · 파레토 계산 범위(43~49) 밖');},2);};
W['w9-scen']=function(b){var S=P9.scen,svg=b.querySelector('#sc9-svg'),o=b.querySelector('#sc9-out');b.querySelector('#sc9-tb').innerHTML=K.table(['슬래그 단가','clinker','slag','limestone','gypsum','blaine','원가(원/t)','예측 강도','SO3(%)'],S.map(function(r){return [K.w(r[0])+'원',r[1],r[2],r[3],r[4],r[5],r[6],r[7],r[8]]}));
 K.btns(b.querySelector('#sc9-bt'),['최적 배합 막대','파레토 경계'],function(i){if(i==0){Chart.bars(svg,{labels:S.map(function(r){return K.w(r[0])+'원'}),series:[{name:'clinker',values:S.map(function(r){return r[1]*100}),color:'#9aa5aa'},{name:'slag',values:S.map(function(r){return r[2]*100}),color:'#2bb3a8'},{name:'limestone+gypsum',values:S.map(function(r){return (r[3]+r[4])*100}),color:'#f1b646'}],min:0,max:100,h:230,values:true,fmt:function(v){return K.f(v,1)}});o.innerHTML='단가만 바꿨는데 슬래그 <b>24.5% → 17.3% → 0%</b>. 세 해 모두 예측 강도 45.4~45.5로 제약을 딱 지킵니다. 실행 시간 약 '+P9.scen_sec+'초.';}
 else{var p=P9.pareto;K.scatter(svg,{pts:[],xr:[42.5,49.5],yr:[53000,63000],xl:'목표 강도 (MPa)',yl:'최소 원가 (원/t)',vl:[P9.goal],lines:[{p:p,c:'#2bb3a8',dots:true}],fy:function(v){return K.w(v)},fx:function(v){return K.f(v,1)}});o.innerHTML='강도 1 MPa당 평균 <b>'+K.w(P9.pareto_slope)+'원/t</b> · 43→46은 1,847원, 46→47 한 걸음에 3,134원 — 46 이후 가팔라짐 · 빨간 점선 = 목표 + 마진 45.4';}});};
W['w9-cmp']=function(b){var R=[['선형회귀 (16변수)',P9.lr.tr,P9.lr.te,P9.lr.rmse,P9.lr.mae],['XGBoost (16변수)',P9.xgb_tr,P9.xgb.r2,P9.xgb.rmse,'—'],['XGBoost + 파생 변수','—',P9.xgb2.r2,P9.xgb2.rmse,'—'],['랜덤 포레스트 (16변수)',P9.rf.tr,P9.rf.te,P9.rf.rmse,P9.rf.mae],['회귀 4변수 (별지, 전체 2,000행)','—',P9.ols4.r2+' *','—','—']];
 K.hbars(b.querySelector('#cm9-svg'),[['선형회귀',P9.lr.te,'#2bb3a8'],['XGBoost',P9.xgb.r2,'#82b8ff'],['XGB+파생',P9.xgb2.r2,'#82b8ff'],['랜덤 포레스트',P9.rf.te,'#f1b646'],['회귀 4변수 *',P9.ols4.r2,'#6b6f86']],{max:1,fmt:function(v){return K.f(v,3)}});
 b.querySelector('#cm9-tb').innerHTML=K.table(['모델','학습 R²','시험 R²','시험 RMSE','시험 MAE'],R)+'<p style="font-size:13px;color:var(--muted)">* 4변수 회귀는 별지처럼 2,000행 전체로 맞춘 R²(시험 아님). 나머지는 같은 random_state=42 80/20 나누기.</p>';};
W['w9-duel']=function(b){var k=b.querySelector('#du9-k');K.btns(b.querySelector('#du9-bt'),['슬래그 25,000원','슬래그 45,000원','슬래그 60,000원'],function(i){var ps=[25000,45000,60000][i],best=null,cheap=null;P9.grid.forEach(function(row,si){row.forEach(function(g,bj){var s=si*.025,bl=3200+bj*100,c=.9-s,kwh=40+.012*(bl-3600)+30*(s-.1),cost=c*60000+s*ps+400+1500+150*kwh,o={s:s,bl:bl,str:g[0],cost:cost};if(!best||o.str>best.str)best=o;if(o.str>=P9.goal&&(!cheap||o.cost<cheap.cost))cheap=o;});});
 k.innerHTML='<div class="kpi r"><b>'+K.w(best.cost)+'원</b><span>주판봇 · 슬래그 '+K.f(best.s*100,1)+'% · 분말도 '+best.bl+' · '+K.f(best.str,1)+' MPa</span></div><div class="kpi g"><b>'+K.w(cheap.cost)+'원</b><span>초파리 · 슬래그 '+K.f(cheap.s*100,1)+'% · 분말도 '+cheap.bl+' · '+K.f(cheap.str,1)+' MPa</span></div>';
 sayV('e10','<b>초파리 승.</b> 둘 다 목표 '+P9.goal+' MPa를 넘지만, 주판봇 배합은 1톤에 <b>'+K.w(best.cost-cheap.cost)+'원</b> 더 비쌉니다. 연 100만 톤이면 '+K.w((best.cost-cheap.cost)*1e6/1e8)+'억 원. 쓰지 않는 강도에도 돈이 듭니다. (격자 121개 탐색이라 차분 진화 해와 조금 다릅니다)');});};
'''

CH['js'] = data('data_w09.js') + KIT + _JS

# ── 실습 리포트 ───────────────────────────────────────────────
RP = {
 'title': '강도 1 MPa의 값은 얼마인가? — 시멘트 2,000배치로 찾은 가장 싼 배합과 그 한계',
 'eyebrow': '9주차 실습 리포트 · SHAP · 회귀 기준선 · 원가 최적화 · cement_batches 2,000행',
 'desc': '스마트 제조 9주차 실습 리포트 — 목표 42.5 MPa에 마진 2.9를 지키는 가장 싼 배합은 슬래그 단가에 따라 54,791~60,831원/t이며, 강도 1 MPa를 더 올리는 데 평균 1,436원/t이 든다는 결과를 박사가 근거·반론과 함께 정리합니다.',
 'lead': '지침서의 실습 1·2를 처음부터 다시 돌렸습니다. 예상 결과와 모든 숫자가 일치했고, 하나가 새로 보였습니다 — 변수를 모두 넣은 선형회귀가 XGBoost보다 시험 점수가 높았습니다.',
 'cover_mood': 'e07',
 'summary': {
   'finding': '목표 42.5 MPa + 마진 2.9를 지키는 가장 싼 배합은 슬래그 25,000원일 때 1톤 54,791원(기준 배합보다 3,609원 싸다)이고, 강도 1 MPa의 값은 평균 1,436원/t이다. 다만 답은 슬래그 단가에 따라 크게 바뀌고, 강도 모델 자체는 단순한 선형회귀가 더 잘 맞혔다.',
   'evidence': ['<span class="fact">사실</span> XGBoost 시험 R² 0.701, RMSE 1.80 MPa · 파생 변수 모델 0.713, 1.76 MPa → 마진 1.65 × 1.76 = 2.9 MPa',
                '<span class="fact">사실</span> 슬래그 25,000 · 45,000 · 60,000원에서 최적 슬래그 24.5% · 17.3% · 0%, 원가 54,791 · 59,699 · 60,831원/t',
                '<span class="fact">사실</span> 목표 43 → 49 MPa에서 최소 원가 53,616 → 62,234원/t, 46 → 47 구간이 3,134원으로 가장 가파르다',
                '<span class="interp">해석</span> 데이터는 「가마 온도를 내리면 강도가 오른다」고 말하지만(상관 −0.25), 원료 품질이라는 측정되지 않은 원인 때문이다',
                '<span class="fact">사실</span> 같은 80/20 나누기에서 16변수 선형회귀 시험 R² 0.737 &gt; XGBoost 0.701 &gt; 랜덤 포레스트 0.626(학습 0.949)'],
   'fig': ('fig', {'id': 'fig-r9-1', 'cap': '[그림 1] 목표 강도별 최소 원가 — 파레토 경계 (슬래그 25,000원, 단위: 원/t)', 'w': 'r9-par', 'alt': '목표 43부터 49 MPa까지 최소 원가 53,616, 53,783, 54,715, 55,463, 58,597, 60,001, 62,234원. 46에서 47 사이가 가장 가파르다', 'src': '출처: cement_batches.csv, 차분 진화(seed 0), 저자 계산'}),
 },
 'sections': [
  {'id': 'sec-r9-1', 'nav': '들어가며', 'title': '들어가며 — 「가장 강한 배합」이 답이 아니라면', 'blocks': [
    ('p', '시멘트 강도를 맞히는 AI는 이미 있다(R² 0.70). 현장이 묻는 것은 두 가지다. 무엇이 이 배치의 강도를 정했나, 그리고 목표 강도를 지키며 가장 싸게 만들려면 무엇을 바꾸나.'),
    ('p', '강도만 보면 답은 늘 「클링커를 늘려라」다. 원가를 붙이면 답이 달라지고, 단가가 바뀌면 또 달라진다. 이 리포트는 그 바뀌는 모습을 숫자로 적는다.'),
    ('memo', 'e08', '모든 숫자는 교육용 가상 데이터와 가상 단가로 계산했습니다. 공장에 옮길 때는 「구조」만 가져가세요.')]},
  {'id': 'sec-r9-2', 'nav': '배경', 'title': '배경 — 데이터와 확인 카드 A', 'blocks': [
    ('p', 'cement_batches.csv는 배치 2,000개 × 18열이다. 성분 6종과 유리석회, 구성 비율 5종(합 = 1), 분말도·분쇄 전력·가마 온도·산소, 그리고 28일 강도. 데이터를 만든 식(make_data.py)에는 원료 품질 q가 있지만 CSV에는 없다 — 일부러 숨긴 교란변수다.'),
    ('table', {'id': 'tab-r9-1', 'cap': '<표 1> 확인 카드 A 판정 (강의 예시)', 'head': ['변수', '판정', '근거'], 'src': '출처: 6주차 교안 확인 카드 A 적용표',
               'rows': [['blaine', '채택', '원리·조절 ✓, 짝(mill_kwh)은 결과 변수'], ['slag', '채택', '배합 비율로 직접 조절'], ['clinker', '채택', '합 = 1 제약으로 석고·석회석과 묶임'],
                        ['C3S', '보류', '원료 배합으로 간접 조절'], ['mill_kwh', '제외', '분말도의 결과 — 원가 항목'], ['kiln_temp', '보류', '원료 품질 교란 의심']]})]},
  {'id': 'sec-r9-3', 'nav': '방법', 'title': '방법 — 지침서 그대로, 한 줄도 바꾸지 않고', 'blocks': [
    ('table', {'id': 'tab-r9-2', 'cap': '<표 2> 계산 순서 (출처: 6주차 실습 지침서 셀 5~20)', 'head': ['단계', '설정'], 'src': '출처: analysis/w09_cement.py',
               'rows': [['강도 모델', 'XGBoost n_estimators 400 · max_depth 4 · learning_rate 0.05 · subsample 0.9 · 80/20 (random_state 42)'],
                        ['해설', 'SHAP TreeExplainer · 파생 변수 LSF·SM·AM·C3S·C2S (CaO·SiO2 제외)'],
                        ['원가', '단가 60,000·25,000·8,000·30,000원/t, 전력 150원/kWh, kWh = 40 + 0.012(blaine−3600) + 30(slag−0.10)'],
                        ['고정 조건', '성분·가마·산소 = 최근 300배치 평균, flyash 0'],
                        ['제약', '예측 강도 ≥ 42.5 + 1.65 × RMSE · 석고 0.03~0.06 · SO3 ≤ 3.5%'],
                        ['탐색', 'differential_evolution seed 0 · maxiter 200 · popsize 15 · polish False']]}),
    ('memo', 'e10', '지침서의 「예상 결과」와 소수 둘째 자리까지 같게 나왔습니다(R² 0.701·0.713, 기준값 45.97, 시나리오 3개, 파레토 7점). 같은 라이브러리 버전이면 누가 돌려도 같은 숫자입니다.')]},
  {'id': 'sec-r9-4', 'nav': '결과', 'title': '결과', 'blocks': [
    ('table', {'id': 'tab-r9-3', 'cap': '<표 3> 슬래그 단가 시나리오 (목표 + 마진 45.4 MPa)', 'head': ['슬래그 단가', 'clinker', 'slag', 'blaine', '원가(원/t)', '예측 강도', 'SO3'], 'src': '출처: 저자 계산 (3개 시나리오 약 11초)',
               'rows': [['25,000원', '0.650', '0.245', '4,123', '54,791', '45.4', '2.91'], ['45,000원', '0.717', '0.173', '3,803', '59,699', '45.4', '3.13'], ['60,000원', '0.890', '0.000', '3,423', '60,831', '45.5', '3.25']]}),
    ('p', '<span class="fact">사실</span> 단가 하나만 바꿨는데 슬래그 비율이 24.5%에서 0%로 움직였다. 슬래그가 비싸지자 AI는 슬래그 대신 클링커로 강도를 채우고, 분말도도 4,123에서 3,423으로 내려 전력비를 아꼈다.'),
    ('fig', {'id': 'fig-r9-2', 'cap': '[그림 2] 시나리오별 최적 배합 구성 (단위: %)', 'w': 'r9-mix', 'alt': '슬래그 25,000원: 클링커 65, 슬래그 24.5. 45,000원: 71.7, 17.3. 60,000원: 89, 0', 'src': '출처: 저자 계산'}),
    ('p', '<span class="fact">사실</span> 파레토 경계(그림 1)의 평균 기울기는 1 MPa당 1,436원/t이다. 46 → 47 MPa 한 걸음이 3,134원으로 가장 비싸다. <span class="interp">해석</span> 목표를 1 MPa 높게 잡는 습관은 연 100만 톤 공장이면 한 해 14억 원 남짓이 된다.'),
    ('table', {'id': 'tab-r9-4', 'cap': '<표 4> 같은 80/20 나누기에서 모델 비교', 'head': ['모델', '학습 R²', '시험 R²', '시험 RMSE (MPa)'], 'src': '출처: 저자 계산 (Colab 회귀 코드 재현 포함)',
               'rows': [['선형회귀 16변수 (표준화)', '0.754', '0.737', '1.69'], ['XGBoost 16변수', '0.948', '0.701', '1.80'], ['XGBoost + 파생 변수', '—', '0.713', '1.76'], ['랜덤 포레스트 16변수', '0.949', '0.626', '2.01']]})]},
  {'id': 'sec-r9-5', 'nav': '반론', 'title': '반론과 다른 설명', 'blocks': [
    ('p', '<b>「AI 모델이 필요 없었던 것 아닌가?」</b> 시험 R²만 보면 선형회귀가 이겼다. 이 데이터의 강도식은 대부분 직선 합이고(분말도 포화와 슬래그×C3S만 굽음), 400배치로는 굽은 부분의 이득이 직선의 안정성을 넘지 못했다. <span class="interp">해석</span> 2부 최적화에 선형회귀를 넣으면 분말도 포화를 못 보므로, 분말도를 상한까지 올리는 답이 나올 수 있다. 두 모델로 각각 최적화해 답을 비교하는 것이 다음 실험이다.'),
    ('p', '<b>「가마 온도를 보류한 것은 지나치게 조심스러운가?」</b> 데이터만 보면 온도를 내리는 쪽이 이득이다. 그러나 데이터를 만든 식에서는 온도가 높을수록 유리석회가 줄어 강도가 오른다. 데이터의 음(−) 관계는 원료 품질이 온도와 강도를 함께 움직인 흔적이다. <span class="guess">추측</span> 실제 공장이라면 원료 품질 지표(예: 원료 LSF 변동)를 추가로 기록하면 이 교란을 일부 걷어낼 수 있다.'),
    ('memo', 'e09', '별지는 「XGBoost가 회귀의 1.5배」라고 썼습니다. 네 변수 회귀(0.45)와의 비교였고, 변수 수를 맞추면 결론이 뒤집힙니다. 비교는 늘 같은 조건에서 합니다.')]},
  {'id': 'sec-r9-6', 'nav': '의의와 한계', 'title': '의의와 한계', 'blocks': [
    ('p', '의의 — 단가표 하나만 바꾸면 다시 돌릴 수 있는 계산표가 생겼다. 슬래그 단가가 바뀔 때마다 최적 배합과 원가를 20초 안에 다시 낸다.'),
    ('p', '한계 — ① 데이터·단가·전력식은 모두 가상값이다. ② 최적 배합은 최근 300배치 평균 조건을 가정했다(원료가 바뀌면 답도 바뀐다). ③ 슬래그 25,000원 해의 분말도 4,123은 탐색 상한 4,200에 가깝다. ④ 시험 배치로 확인하기 전까지 모든 해는 가설이다.')]},
 ],
 'refs': ['안상선 (2026). 스마트 제조 6주차 「무엇이 강도를 정하고, 얼마에 만들 것인가」 강의 교안 · 별지 「강도를 숫자로 설명하기」.',
          '안상선 (2026). 6주차 실습 지침서 · 종합 실습 지침서 (Google Colab), cement_batches.csv, make_data.py.',
          'Lundberg, S. M., &amp; Lee, S.-I. (2017). A Unified Approach to Interpreting Model Predictions. NeurIPS 30.',
          'Storn, R., &amp; Price, K. (1997). Differential Evolution. Journal of Global Optimization, 11, 341–359.',
          'Chen, T., &amp; Guestrin, C. (2016). XGBoost: A Scalable Tree Boosting System. KDD.'],
 'sources': [('데이터', 'cement_batches.csv (교육용 가상, 2,000행)'), ('계산', 'analysis/w09_cement.py')],
 'notes': '단가·분쇄 전력식·관리 범위는 예시값, 나머지는 저자 계산.',
 'back': ('index.html', '9주차 본문'),
 'next': ('../w10/index.html', '10주차 기어 A·B편'),
}
RP['js'] = data('data_w09.js') + KIT + r'''
W['r9-par']=function(s){var p=D9.pareto;K.scatter(s,{pts:[],xr:[42.5,49.5],yr:[53000,63000],xl:'목표 강도 (MPa)',yl:'최소 원가 (원/t)',vl:[D9.goal],lines:[{p:p,c:'#2bb3a8',dots:true}],fy:function(v){return K.w(v)},fx:function(v){return K.f(v,1)}});};
W['r9-mix']=function(s){var S=D9.scen;Chart.bars(s,{labels:S.map(function(r){return K.w(r[0])+'원'}),series:[{name:'clinker',values:S.map(function(r){return r[1]*100}),color:'#9aa5aa'},{name:'slag',values:S.map(function(r){return r[2]*100}),color:'#2bb3a8'}],min:0,max:100,h:220,values:true,fmt:function(v){return K.f(v,1)}});};
'''
