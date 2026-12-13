// 스마트 제조 연구실 · 챕터별 3D 장면 — 차시마다 업종이 다른 실제 공정 라인
import { P, processLine, wall } from './sf3d.js';

function hudButtons(stage, items, onPick, start = 0) {
  const h = stage.querySelector('#hud2'); if (!h) return;
  h.innerHTML = '';
  items.forEach((t, i) => { const b = document.createElement('button'); b.className = 'bt'; b.type = 'button'; b.textContent = t; b.onclick = () => { h.querySelectorAll('.bt').forEach((x, j) => x.classList.toggle('on', j === i)); onPick(i); }; h.appendChild(b); });
  h.children[start] && h.children[start].classList.add('on');
}
const crowd = (x, z) => [{ key: 'x1', x, z, pose: 'cheer', tip: '미공개 X1' }, { key: 'x2', x: x + 1.4, z: z - .2, pose: 'think', tip: '미공개 X2' }, { key: 'x3', x: x + 2.6, z: z + .2, pose: 'wave', tip: '미공개 X3' }];
const rng = s => () => ((s = (s * 16807) % 2147483647) / 2147483647);


// 12~14주 공용 · H빔 라인 (한빛금속, 가상) — 절단·용접 3대·도장 건조 오븐·검사·출하 + 주차별 게시판
async function hbeam(api, stage, wk) {
  const T = { 12: 'H빔 라인 · 생산일보와 점검일지', 13: 'H빔 라인 · 품질보고서와 8D', 14: 'H빔 라인 · 작업지시서와 SOP', 15: 'H빔 라인 · 문서 자동화 과제 세트' }[wk];
  wall(api, { title: '한빛금속(가상) ' + T, len: 50 });
  processLine(api, [
    { type: 'cutter', name: '절단', tip: 'H빔 소재 절단', w: 2 },
    { type: 'robot', name: '용접 1·2·3호', tip: '용접기 3대 · 1대당 시간당 5본 (라인 15본/시)', w: 3, ly: 5, opts: { ph: 0 } },
    { type: 'oven', name: '도장 건조 오븐', tip: '평소 176.5 ± 3σ → 173.6~179.4°C · 버너 2번 노즐', w: 5, opts: { len: 5 } },
    { type: 'gate', name: '도막·외관 검사', tip: '도막 두께 기준 80µm · NG 판정', w: 2.2, opts: { color: '#5ee39c' } },
    { type: 'packer', name: '출하', tip: '로트 HB-1211-03 등', w: 2.6 },
  ], { x0: -19, z: 1.2, colors: ['#9aa5aa', '#c9a24a', '#5c7d8f', '#dfe6e8'], speed: .028, items: 9 });
  const g = api.group({ x: -14, z: -7.6 });
  let bars = [], title = '';
  if (wk === 12) { bars = [['08', 15], ['09', 16], ['10', 14], ['11', 15], ['12', 0], ['13', 9], ['14', 8], ['15', 13], ['16', 15]]; title = '12/11 주간조 시간대별 생산(본) · 13~15시 오븐 168°C'; }
  if (wk === 13) { bars = [['도장', 24], ['용접', 15], ['치수', 9], ['스크래치', 7], ['기타', 4]]; title = '주간 NG 59본 파레토 · 도장 두께 부족 40.7%'; }
  if (wk === 14) { bars = [['기본 능력', 240], ['노즐 청소', -10], ['용접 3호', -3.3], ['가용', 226.7], ['계획', 226]]; title = '능력 계산(본) · 여유 0.7본 ⚠'; }
  if (wk === 15) { bars = [['과제1', 10], ['과제2', 10], ['과제3', 15], ['과제4', 20], ['과제5', 15], ['과제6', 20], ['과제7', 10]]; title = '과제 일곱 개 배점 예시(점) · 합 100'; }
  const mx = Math.max(...bars.map(b => Math.abs(b[1])));
  bars.forEach((b, i) => { const h = Math.max(.08, Math.abs(b[1]) / mx * 4); const c = b[1] < 0 ? '#f0604d' : (wk === 12 && (b[0] === '13' || b[0] === '14')) || (wk === 13 && i === 0) || (wk === 15 && b[1] === 20) ? '#f1b646' : '#2bb3a8';
    api.box(1, h, 1, c, { parent: g, x: i * 1.35, y: h / 2, tip: `<b>${b[0]}</b> · ${b[1]}` }); api.label(b[0], { parent: g, x: i * 1.35, y: h + .5, size: .4, bg: 'none' }); });
  api.label(title, { parent: g, x: (bars.length - 1) * .67, y: 5.5, size: .55 });
  const DOCS = { 12: ['생산일보', '점검일지'], 13: ['품질 주간보고', '8D 시정조치'], 14: ['작업지시서', 'SOP-07', '현장 게시 한 장'], 15: ['생산일보', '점검일지', '주간보고', '8D', '작업지시서', 'SOP-07'] }[wk];
  const DX = wk === 15 ? 2.85 : 3.2, D0 = wk === 15 ? 6 : 8;
  DOCS.forEach((d, i) => { const x = D0 + i * DX; api.box(wk === 15 ? 2.3 : 2.6, 3.2, .12, '#f3efe2', { x, y: 3, z: -8.7, tip: wk === 15 ? `<b>과제 ${i + 1} · ${d}</b> · 약한 프롬프트 vs 표준 프롬프트 → 검수 기록표` : `<b>${d}</b> · AI 초안 → 사람 검수 → 결재` }); api.label(d, { x, y: 4.2, z: -8.5, size: .45, bg: 'none', color: '#1d1d1d' }); for (let k = 0; k < 4; k++) api.box(wk === 15 ? 1.8 : 2, .08, .02, '#9aa5aa', { x, y: 3.4 - k * .45, z: -8.62 }); if (wk === 15 && i < DOCS.length - 1) api.box(.5, .12, .12, '#f1b646', { x: x + DX / 2, y: 3, z: -8.6 }); });
  if (wk === 15) ['트리거', 'AI 처리', '사람 검수', '전달'].forEach((t, i) => { const x = 8 + i * 3.6; api.box(2.8, .9, .9, i === 2 ? '#f1b646' : '#2bb3a8', { x, y: .45, z: -5.8, tip: `<b>과제 7 · ${t}</b>` + (i === 2 ? ' — 전달 앞에 반드시' : '') }); api.label(t, { x, y: 1.5, z: -5.8, size: .45 }); if (i < 3) api.box(.7, .1, .2, '#9aa5aa', { x: x + 1.8, y: .45, z: -5.8 }); });
  await api.chars([{ key: 'doctor', x: 3, z: 6.4, ry: -.3, pose: 'explain' }, { key: 'haru', x: 1.2, z: 6.7, pose: 'hold' }, { key: 'fruitfly', x: 9, z: -4.4, ry: Math.PI * .9, pose: 'think' }, { key: 'jupanbot', x: -4, z: -3.6, ry: .8, pose: 'cheer' }, { key: 'sia', x: 12, z: 5.6, pose: 'referee' }, { key: 'moa', x: 13.6, z: 5.9, pose: 'hold' }, ...crowd(-17, 6.5)]);
}

export const scenes = {

  // 첫 화면 · 15주 캠퍼스 공장
  async hub(api, stage) {
    const C = window.CHAPS || [];
    const col = { built: '#2bb3a8', review: '#f1b646', slot: '#4a4f63', app: '#82b8ff' };
    const TYPE = { w01: 'injection', w02: 'cutter', w03: 'freezer', w04: 'oven', w05: 'cnc', w06: 'tank', w07: 'gate', w08: 'panel', w09: 'tank', w10: 'gate', w11: 'panel', w12: 'robot', w13: 'oven', w14: 'packer', w15: 'tank', appA: 'rack', appB: 'cnc' };
    wall(api, { title: '스마트 제조 연구실 — 15주 공장 캠퍼스', len: 56, z: -12 });
    const pos = [];
    C.forEach((c, i) => {
      let x, z;
      if (c.slug === 'appA') { x = -25; z = 0; } else if (c.slug === 'appB') { x = 25; z = 0; }
      else if (i < 8) { x = -19.5 + i * 5.6; z = 5; } else { x = 19.5 - (i - 8) * 5.6; z = -5; }
      pos.push([x, z]);
      const st = c.status, base = api.box(4.6, .25, 4.2, st === 'slot' ? '#262a36' : '#1f3a3f', { x, z, y: .12, tip: `<b>${c.num} · ${c.title}</b><br>${c.factory}<br>${c.statusKo}`, href: c.href });
      const T = TYPE[c.slug]; const opts = { x, z: z - .4, tip: `<b>${c.num} · ${c.title}</b><br>${c.factory}<br>${c.statusKo}`, href: c.href, onClick: () => { location.href = c.href; } };
      if (T === 'injection') P.injection(api, { ...opts, x: x }).scale.setScalar(.7); else if (T === 'oven') P.oven(api, { ...opts, len: 3.4 }); else if (T === 'freezer') P.freezer(api, { ...opts, len: 3.4 }); else P[T](api, opts);
      api.box(4.6, .12, .3, col[st === 'built' && c.review ? 'review' : st], { x, z: z + 2.05, y: .3, m: { emissive: col[st === 'built' && c.review ? 'review' : st], emissiveIntensity: st === 'slot' ? .1 : .6 } });
      api.label(`${c.num}  ${c.short}`, { x, y: 4.4, z, size: 1.0, border: col[st === 'built' && c.review ? 'review' : st], color: st === 'slot' ? '#9d9bb8' : '#e8f1f2', href: c.href, onClick: () => { location.href = c.href; } });
      if (st === 'slot') api.label('준비 중', { x, y: 3.3, z, size: .45, bg: 'none', color: '#9d9bb8' });
    });
    // 주차 순서 컨베이어
    const T = api.THREE;
    for (let i = 0; i < 14; i++) { const a = pos[i], b = pos[i + 1]; const len = Math.hypot(b[0] - a[0], b[1] - a[1]); const m = api.box(len, .1, .5, '#24404a', { x: (a[0] + b[0]) / 2, z: (a[1] + b[1]) / 2, y: .05, shadow: false }); m.rotation.y = -Math.atan2(b[1] - a[1], b[0] - a[0]); }
    const tokens = []; for (let k = 0; k < 6; k++) { const t = api.box(.5, .4, .5, '#5ee39c', { y: .4 }); t.userData.u = k / 6; tokens.push(t); }
    api.tick((t, dt) => tokens.forEach(m => { const u = (m.userData.u + (dt > 0 && dt < 1 ? dt : 0) * .02) % 1; m.userData.u = u >= 0 ? u : 0; const f = m.userData.u * 14, i = Math.min(13, Math.max(0, Math.floor(f))), r = f - i; const a = pos[i], b = pos[i + 1]; if (!a || !b) return; m.position.x = a[0] + (b[0] - a[0]) * r; m.position.z = a[1] + (b[1] - a[1]) * r; m.material = api.mat(i === 5 ? '#f1b646' : i < 7 ? '#5ee39c' : '#4a4f63'); }));
    await api.chars([{ key: 'doctor', x: -6, z: 9.5, ry: .2, pose: 'wave', tip: '박사', unit: 2.4 }, { key: 'haru', x: -3.8, z: 9.8, pose: 'wave', tip: '조수(하루)', unit: 2.4 }, { key: 'fruitfly', x: -1.6, z: 9.6, pose: 'think', tip: '초파리 연구원', unit: 2.4 }, { key: 'jupanbot', x: .6, z: 9.9, pose: 'cheer', tip: '주판봇', unit: 2.4 }, { key: 'sia', x: 2.8, z: 9.6, pose: 'idle', tip: '인턴 시아 (조수1)', unit: 2.4 }, { key: 'moa', x: 5, z: 9.9, pose: 'wave', tip: '인턴 모아 (조수2)', unit: 2.4 }, { key: 'x1', x: 8, z: 10.5, pose: 'cheer', unit: 2.4 }, { key: 'x2', x: 9.8, z: 10.3, unit: 2.4 }, { key: 'x3', x: 11.4, z: 10.6, pose: 'wave', unit: 2.4 }]);
  },
  // 1주차 · 사출성형 A라인 + 스마트공장 수준 레이어
  async w01(api, stage) {
    wall(api, { title: '사출성형 · 플라스틱 — 기준 데이터셋 A라인', len: 44 });
    processLine(api, [
      { type: 'hopper', name: '원료 건조·투입', tip: '플라스틱 알갱이(펠릿)를 말려서 넣습니다.', w: 2 },
      { type: 'injection', name: '사출 성형', tip: '녹인 수지를 금형에 밀어 넣어 모양을 만듭니다. 캐비티별 불량·사이클타임이 여기서 생깁니다.', w: 5 },
      { type: 'robot', name: '취출 로봇', tip: '금형에서 제품을 꺼냅니다.', w: 2 },
      { type: 'gate', name: '비전 검사', tip: '카메라로 외관 불량을 봅니다.', w: 1 },
      { type: 'packer', name: '포장·출하', tip: '박스에 담고 바코드를 붙입니다.', w: 4 },
    ], { x0: -16, colors: ['#c9a24a', '#3f7fb5', '#3f7fb5', '#5ee39c'], itemShape: 'cyl' });
    const L = {}; const add = (lv, o) => { (L[lv] = L[lv] || []).push(o); o.visible = false; return o; };
    add(1, api.label('바코드 실적 입력', { x: 9.5, y: 3, z: 1.6, size: .45 }));
    add(2, P.panel(api, { x: -4, z: 3.5, ry: Math.PI / 2, screen: '#f1b646', tip: '중간1 · 실시간 현황판' })); add(2, api.label('실시간 현황판', { x: -4, y: 2.9, z: 3.5, size: .45 }));
    [-12, -5, 1].forEach((x, i) => add(3, P.sensor(api, { x, z: -1.5, ph: i, tip: '중간2 · 온도·압력 센서 → 원인 분석' })));
    add(3, api.label('센서 → 원인 분석·조건 보정', { x: -5, y: 2.6, z: -1.6, size: .45 }));
    add(4, P.panel(api, { x: 6, z: 3.8, ry: Math.PI / 2, screen: '#5ee39c', tip: '고도화 · AI가 조건을 제안, 사람이 승인' })); add(4, api.label('AI 제안 → 사람 승인', { x: 6, y: 2.9, z: 3.8, size: .45 }));
    const names = ['미적용', '기초', '중간1', '중간2', '고도화'];
    const sign = api.label('', { x: 0, y: 7.2, z: -8.5, size: .8, border: '#2bb3a8' });
    function pick(lv) { for (const k in L) L[k].forEach(o => o.visible = +k <= lv); api.relabel(sign, '스마트공장 수준: ' + names[lv], { border: '#2bb3a8', size: .8 }); api.render(); }
    hudButtons(stage, names, pick, 2); pick(2);
    window.SF_LEVEL = lv => { pick(lv); const h = stage.querySelector('#hud2'); if (h) [...h.children].forEach((b, j) => b.classList.toggle('on', j === lv)); };
    P.forklift(api, { x: 14, z: 5, path: [[12, 5.5], [16, 2]] });
    await api.chars([{ key: 'doctor', x: -10, z: 5, ry: .3, pose: 'explain', tip: '박사' }, { key: 'haru', x: -8.4, z: 5.4, pose: 'wave', tip: '조수(하루)' }, { key: 'fruitfly', x: -2, z: 5, pose: 'think', tip: '초파리 연구원' }, { key: 'jupanbot', x: -.4, z: 5.3, pose: 'cheer', tip: '주판봇' }, { key: 'sia', x: 3.5, z: 5, pose: 'idle', tip: '인턴 시아' }, { key: 'moa', x: 5, z: 5.3, pose: 'wave', tip: '인턴 모아' }, ...crowd(-15, 6)]);
  },

  // 2주차 · 케이블 하네스 조립 라인 + 작업지시서 토큰
  async w02(api, stage) {
    wall(api, { title: '전장 부품 · 케이블 하네스 조립', len: 44 });
    processLine(api, [
      { type: 'rack', name: '전선 릴 보관', tip: '2.5m 케이블 원자재', w: 4, opts: { n: 2, box: '#3f7fb5' } },
      { type: 'cutter', name: '절단·탈피', tip: '케이블을 2.5m로 자르고 피복을 벗깁니다.', w: 2 },
      { type: 'cutter', name: '단자 압착', tip: '단자 HSG-A8P를 4가닥에 압착합니다.', w: 2 },
      { type: 'gate', name: '인출력 시험', tip: '5V/10mA 이상 · 불량 허용 0/100', w: 1, opts: { color: '#f1b646' } },
      { type: 'packer', name: '결속·포장', tip: '묶음 단위로 포장합니다.', w: 4 },
    ], { x0: -16, colors: ['#3f7fb5', '#d672d6', '#e8a33d', '#5ee39c'], itemShape: 'cyl', speed: .04 });
    const toks = ['B7-2203', '케이블', '2.5m', '×4가닥', '압착', 'HSG-A8P', '인출력', '5V', '10mA', '0/100'];
    const Wt = [.10, .04, .08, .07, .12, .14, .09, .12, .12, .12];
    const T = api.THREE; const beams = [];
    P.panel(api, { x: 12, z: 4, ry: -Math.PI / 2, screen: '#d672d6', tip: 'QWEN 단말 · 작업지시서를 토큰으로 읽고 신입용 5줄 요약을 만듭니다' });
    api.label('QWEN 단말', { x: 12, y: 3, z: 4, size: .5 });
    toks.forEach((t, i) => {
      const x = -13 + i * 2.4, y = 6.2 + (i % 2) * .7;
      api.label(t, { x, y, z: -3, size: .5, border: '#d672d6', tip: `토큰 ${i + 1} · 「${t}」` });
      const g = new T.CylinderGeometry(.02 + Wt[i] * .25, .02 + Wt[i] * .25, 1, 6);
      const m = new T.Mesh(g, new T.MeshStandardMaterial({ color: '#f0604d', emissive: '#f0604d', emissiveIntensity: .6, transparent: true, opacity: .2 + Wt[i] * 4 }));
      const a = new T.Vector3(x, y - .4, -3), b = new T.Vector3(12, 2.2, 4);
      m.position.copy(a.clone().add(b).multiplyScalar(.5)); m.scale.y = a.distanceTo(b); m.quaternion.setFromUnitVectors(new T.Vector3(0, 1, 0), b.clone().sub(a).normalize());
      api.scene.add(m); api.hover(m, `「${t}」 어텐션 가중치 ${Wt[i].toFixed(2)} (설명용 값)`); beams.push(m);
    });
    api.label('작업지시서 한 줄 → 토큰 10조각', { x: -2, y: 8, z: -3, size: .65, border: '#2bb3a8' });
    hudButtons(stage, ['어텐션 보기', '토큰만'], i => { beams.forEach(b => b.visible = i === 0); api.render(); });
    await api.chars([{ key: 'doctor', x: 8, z: 5.4, ry: -.4, pose: 'explain' }, { key: 'haru', x: 6.3, z: 5.8, pose: 'think' }, { key: 'fruitfly', x: -3, z: 5, pose: 'think' }, { key: 'jupanbot', x: -4.8, z: 5.3, pose: 'cheer' }, { key: 'sia', x: 1, z: 5.2, pose: 'idle' }, { key: 'moa', x: 2.6, z: 5.5, pose: 'hold' }, ...crowd(-15, 6)]);
  },

  // 3주차 · 아이스크림·호빵 식품 공장 + 계절지수 냉동창고
  async w03(api, stage) {
    wall(api, { title: '식음료 · 빙과/호빵 공장 — 계절을 타는 라인', len: 46, z: -11 });
    processLine(api, [
      { type: 'tank', name: '배합', tip: '우유·설탕·원료를 섞습니다.', w: 2.4 },
      { type: 'tank', name: '살균', tip: '가열 살균 · 위생 기록', w: 2.4, opts: { color: '#d8dde0', h: 2.4 } },
      { type: 'freezer', name: '동결', tip: '아이스크림 믹스를 얼립니다.', w: 4, opts: { len: 4 } },
      { type: 'packer', name: '충진·포장', tip: '컵·바에 담고 포장합니다.', w: 3 },
      { type: 'freezer', name: '경화 터널', tip: '아주 낮은 온도에서 단단하게 굳힙니다.', w: 4, opts: { len: 4 } },
    ], { x0: -18, z: -5, colors: ['#f6e7cf', '#ffd1e1', '#ff9fbe', '#ff86b8'], speed: .03 });
    P.steamer(api, { x: 12, z: -5, tip: '호빵 라인 · 증숙기 (겨울 성수기)' }); api.label('호빵 증숙', { x: 12, y: 3.4, z: -5, size: .55 });
    const SI = window.SI3 || {}; const months = ['1월', '2월', '3월', '4월', '5월', '6월', '7월', '8월', '9월', '10월', '11월', '12월'];
    api.box(31, .1, 4.6, '#20343b', { x: 0, y: .06, z: 4.4, shadow: false, tip: '냉동창고 · 월별 출하량(계절지수)' });
    api.label('냉동창고 · 월별 출하 = 계절지수', { x: -10, y: 5.6, z: 4.4, size: .6, border: '#82b8ff' });
    const stacks = [], labs = [];
    months.forEach((m, i) => { const x = -13.5 + i * 2.45; stacks.push(api.box(1.8, 1, 1.8, '#ff86b8', { x, z: 4.4, y: .5, tip: m })); labs.push(api.label('', { x, y: 1.5, z: 4.4, size: .5, bg: 'none' })); api.label(m, { x, y: .3, z: 6.1, size: .45, bg: 'none' }); });
    api.box(30, .05, .08, '#f1b646', { y: 2.2, z: 3.2, m: { emissive: '#f1b646', emissiveIntensity: .8 }, tip: '계절지수 1.00 = 평균적인 달' });
    function show(k) { const v = SI[k] || []; const col = { icecream: '#ff86b8', hoppang: '#f1b646', sweet_potato: '#c48a5a' }[k]; stacks.forEach((s, i) => { const h = Math.max(.08, (v[i] || 0) * 2.2); s.scale.y = h; s.position.y = h / 2; s.material = api.mat(col); s.userData.tip = `${months[i]} · 계절지수 ${(v[i] || 0).toFixed(2)}`; api.relabel(labs[i], (v[i] || 0).toFixed(2), { bg: 'none', size: .5 }); labs[i].position.y = h + .5; }); api.render(); }
    hudButtons(stage, ['아이스크림', '호빵', '군고구마'], i => show(['icecream', 'hoppang', 'sweet_potato'][i])); show('icecream');
    P.forklift(api, { x: 15, z: 1, path: [[14, 0], [17, 4]] });
    await api.chars([{ key: 'doctor', x: -15.5, z: 8.6, ry: .5, pose: 'explain' }, { key: 'haru', x: -13.8, z: 8.9, pose: 'hold' }, { key: 'jupanbot', x: -1, z: 8.8, pose: 'cheer' }, { key: 'fruitfly', x: -3, z: 8.6, pose: 'think' }, { key: 'sia', x: 6, z: 8.6, pose: 'idle' }, { key: 'moa', x: 7.6, z: 8.9, pose: 'cheer' }, ...crowd(11, 8.6)]);
  },

  // 4주차 · 판재 경화·검사 라인 (불량품 판정 데이터의 네 변수)
  async w04(api, stage) {
    wall(api, { title: '금속 판재 · 경화·재단·검사 라인', len: 46 });
    const STG = [2, 3, 4]; let on = [true, true, true]; const R = rng(4);
    const line = processLine(api, [
      { type: 'oven', name: '경화 오븐 180℃', tip: 'oven_temp_c · 평균 180℃ 안팎 (판정과 거의 무관했던 변수)', w: 5, opts: { len: 5 } },
      { type: 'cutter', name: '폭 300mm 재단', tip: 'with_mm · 정상 범위 약 297~302.4mm', w: 2.6, ly: 5.4 },
      { type: 'gate', name: '표면 거칠기', tip: 'surface_roughness_um · 4.9μm를 넘으면 이상', w: 2.4, ly: 5.4, opts: { color: '#f1b646' } },
      { type: 'gate', name: '초음파(UT)', tip: 'UT_dB · 27.5dB를 넘으면 내부 결함 의심', w: 2.4, opts: { color: '#82b8ff' } },
      { type: 'gate', name: '폭 측정', tip: '302.5mm를 넘으면 이상', w: 2.4, ly: 5.4, opts: { color: '#d672d6' } },
    ], { x0: -16, colors: ['#9aa5aa', '#b9c6c9', '#b9c6c9', '#b9c6c9'], speed: .03, items: 12, onItem: (m, px, k) => {
      if (m.userData.last == null || px < m.userData.last) m.userData.kind = R() < .18 ? Math.floor(R() * 3) : -1;
      m.userData.last = px;
      const kd = m.userData.kind, caught = kd >= 0 && on[kd] && k >= STG[kd];
      if (caught) m.material = api.mat('#f0604d');
      if (k >= 4) { const d = Math.min(2.6, (px - line.xs[4]) * 1.3); m.position.z = caught ? d : -d; }
    } });
    const X = line.xs[4] + 3.4;
    api.box(2.4, 1.2, 2.2, '#2a6b4a', { x: X, z: -2.8, tip: '정상 상자' }); api.label('정상', { x: X, y: 2, z: -2.8, size: .6 });
    api.box(2.4, 1.2, 2.2, '#7a2a24', { x: X, z: 2.8, tip: '불량 상자' }); api.label('불량', { x: X, y: 2, z: 2.8, size: .6 });
    hudButtons(stage, ['기준 셋 모두', '거칠기만', '초음파만', '폭만'], i => { on = i === 0 ? [true, true, true] : [i === 1, i === 2, i === 3]; });
    await api.chars([{ key: 'doctor', x: 6, z: 5.5, ry: -.3, pose: 'referee' }, { key: 'haru', x: -2, z: 5, pose: 'hold' }, { key: 'fruitfly', x: 2.5, z: -4.5, ry: Math.PI, pose: 'think' }, { key: 'jupanbot', x: .8, z: -4.6, ry: Math.PI, pose: 'cheer' }, { key: 'sia', x: X + 2.6, z: -2.4, ry: -1.4, pose: 'referee' }, { key: 'moa', x: X + 2.6, z: 3, ry: -1.6, pose: 'hold' }, ...crowd(-15, 6)]);
  },

  // 5주차 · CNC 가공 셀 (AI4I) + 작업지시서
  async w05(api, stage) {
    wall(api, { title: '기계 가공 · CNC 밀링 셀 — AI4I 2024', len: 44 });
    const M = window.M5 || []; const colors = { 정상: '#5ee39c', 주의: '#f1b646', 위험: '#f0604d' };
    const board = api.label('설비를 누르면 작업지시서 카드가 뜹니다', { x: 0, y: 8.4, z: -8.4, size: .8, border: '#2bb3a8' });
    processLine(api, [{ type: 'rack', name: '소재 투입', tip: '가공 전 소재', w: 3, opts: { n: 2, box: '#9aa5aa' } }, { type: 'gate', name: '치수 검사', tip: '가공 후 치수·표면 검사', w: 1.5, opts: { color: '#82b8ff' } }, { type: 'packer', name: '출하', tip: '가공품 출하', w: 3 }], { x0: -17, z: 1.4, colors: ['#9aa5aa', '#c9d6d8', '#5ee39c'], labels: true, num: false, speed: .025 });
    const showCard = m => { api.relabel(board, `${m.id} · ${m.label} · ${m.zone} → ${m.act}\n담당 ${m.who} · ${m.due}`, { border: colors[m.zone], size: .8 }); api.render(); if (window.SF_PICK) window.SF_PICK(m.id); };
    M.forEach((m, i) => {
      const x = -12 + (i % 3) * 8, z = -3.5 + Math.floor(i / 3) * 5.5;
      P.cnc(api, { x, z, tip: `<b>${m.id}</b> · ${m.label}<br>${m.zone} → ${m.act}`, onClick: () => showCard(m) });
      P.robot(api, { x: x + 2.6, z, ph: i, tip: '공작물 로딩 로봇' });
      const lamp = api.cyl(.28, .3, colors[m.zone], { x: x - .9, y: 2.6, z, m: { emissive: colors[m.zone], emissiveIntensity: 1 }, tip: `${m.id} · ${m.zone}`, onClick: () => showCard(m) });
      api.label(m.id, { x, y: 3.5, z, size: .55, bg: 'none' });
      api.tick(t => { lamp.material.emissiveIntensity = m.zone === '위험' ? .5 + .5 * Math.sin(t * 6) : 1; });
    });
    P.rack(api, { x: 13, z: 3, n: 3, tip: '공구 보관대 · 교체용 공구' }); api.label('공구 보관대', { x: 13, y: 3.6, z: 3, size: .5 });
    P.forklift(api, { x: 0, z: 6, path: [[-10, 6.5], [10, 6.5]] });
    await api.chars([{ key: 'doctor', x: 9, z: 7.8, ry: -.6, pose: 'explain' }, { key: 'haru', x: 7.3, z: 8, pose: 'hold' }, { key: 'fruitfly', x: -13, z: 7.6, ry: .4, pose: 'think' }, { key: 'jupanbot', x: -11.3, z: 8, pose: 'cheer' }, { key: 'sia', x: 2, z: 8.3, pose: 'referee' }, { key: 'moa', x: 3.7, z: 8.5, pose: 'idle', variant: 'suit' }, ...crowd(-5, 9)]);
  },

  // 6주차 · REVIEW · 면류 공장 라인 + 출하·물류
  async w06(api, stage) {
    wall(api, { title: '식품 · 면류 3사 — 냉면·콩국수·비빔면 여름 라인', len: 48, z: -12 });
    processLine(api, [
      { type: 'tank', name: '반죽 배합', tip: '밀가루·메밀·전분 + 물 (BOM 팩당 소요량)', w: 2.4 },
      { type: 'cutter', name: '제면', tip: '면을 뽑고 자릅니다. 라인당 시간당 850~1,100팩', w: 2 },
      { type: 'oven', name: '숙성·유탕', tip: '냉면은 숙성, 비빔면은 유탕(기름에 튀김)', w: 4, opts: { len: 4, color: '#7a5a3a' } },
      { type: 'freezer', name: '냉각', tip: '식힌 뒤 포장 대기', w: 3, opts: { len: 3 } },
      { type: 'gate', name: '금속검출', tip: '금속검출·중량·밀봉 검사 · 검사·출하대기 6~12시간', w: 1, opts: { color: '#5ee39c' } },
      { type: 'packer', name: '포장', tip: '박스입수 24~30팩', w: 3 },
    ], { x0: -20, z: -6, colors: ['#efe3c4', '#e8d39a', '#c98a4a', '#e0c79a'], speed: .03 });
    const D = [['수도권DC', -14, 5.5], ['중부DC', -5, 6.5], ['영남DC', 5, 6.5], ['호남DC', 14, 5.5]];
    D.forEach(d => { api.box(3, 1.4, 2.2, '#56506e', { x: d[1], z: d[2], tip: `<b>${d[0]}</b> · 물류센터` }); api.label(d[0], { x: d[1], y: 2.3, z: d[2], size: .5 }); });
    const dock = [15, -2]; api.box(4, .6, 3, '#3a3f4f', { x: dock[0], z: dock[1], tip: '출하 도크' }); api.label('출하 도크', { x: dock[0], y: 1.4, z: dock[1], size: .5, bg: 'none' });
    const trucks = D.map((d, i) => { const t = api.box(1.2, .8, .7, '#f1b646', { x: dock[0], z: dock[1], y: .5, tip: `출하 → ${d[0]}` }); t.userData.d = d; t.userData.o = i * .25; return t; });
    api.tick(t => trucks.forEach(k => { const u = (t * .1 + k.userData.o) % 1; const d = k.userData.d; k.position.x = dock[0] + (d[1] - dock[0]) * u; k.position.z = dock[1] + (d[2] - dock[1]) * u; }));
    api.label('2027 여름(6~8월) 생산계획 · REVIEW 종합 실습', { x: -2, y: 7.2, z: -11.5, size: .8, border: '#2bb3a8' });
    await api.chars([{ key: 'doctor', x: -12, z: 1.2, ry: .3, pose: 'explain' }, { key: 'haru', x: -10.4, z: 1.5, pose: 'wave' }, { key: 'fruitfly', x: -6.6, z: 1.2, pose: 'think' }, { key: 'jupanbot', x: -5, z: 1.5, pose: 'cheer' }, { key: 'sia', x: 0, z: 1.2, pose: 'idle' }, { key: 'moa', x: 1.6, z: 1.5, pose: 'cheer' }, ...crowd(6, 1.6)]);
  },

  // 7주차 · 기어 가공 라인 (호빙·열처리·연삭·검사) + 파레토 막대 + 불량 분포도 바닥
  async w07(api, stage) {
    wall(api, { title: '기어 가공 라인 · 불량은 어디서 터지는가', len: 48 });
    const CAUSE = [['twf', '공구 마모', '#f1b646', 4], ['hdf', '열 방출', '#f0604d', 4], ['osf', '과부하', '#d672d6', 3], ['pwf', '전력', '#82b8ff', 2], ['rnf', '무작위', '#9aa5aa', 1]];
    const R = rng(7);
    const line = processLine(api, [
      { type: 'hopper', name: '소재 투입', tip: '기어 소재(단조품) 100개 · UID 001~100', w: 2 },
      { type: 'cnc', name: '호빙(치형 가공)', tip: '회전수 rotational_speed_rpm · 토크 torque_nm · 공구 마모 tool_wear_min', w: 3, ly: 5.2 },
      { type: 'oven', name: '열처리', tip: '공정 온도 − 공기 온도 = temp_diff (열이 빠지는 여유)', w: 4.4, opts: { len: 4.4 } },
      { type: 'cnc', name: '연삭', tip: '치면 연삭 · 마모가 쌓인 공구에 큰 힘이 걸리면 과부하(osf)', w: 3, ly: 5.2, opts: { color: '#c9d6d8' } },
      { type: 'gate', name: '치형 검사', tip: 'machine_failure = 1이면 불량 · 원인 라벨 5종', w: 2.2, opts: { color: '#f1b646' } },
      { type: 'packer', name: '출하', tip: '양품 출하', w: 2.6 },
    ], { x0: -18, z: 1.2, colors: ['#9aa5aa', '#c9a24a', '#e8d39a', '#dfe6e8'], speed: .03, items: 13, itemShape: 'cyl', onItem: (m, px, k) => {
      if (m.userData.last == null || px < m.userData.last) m.userData.bad = R() < .13;
      m.userData.last = px; if (m.userData.bad && k >= 4) m.material = api.mat('#f0604d');
    } });
    // 파레토 막대 (원인 건수) — 벽 앞
    const par = api.group({ x: 9, z: -6 });
    let cum = 0; CAUSE.forEach((c, i) => { cum += c[3]; api.box(1.1, c[3] * .9, 1.1, c[2], { parent: par, x: i * 1.5, y: c[3] * .45, tip: `<b>${c[0]} · ${c[1]}</b><br>${c[3]}건 · 누적 ${(cum / 14 * 100).toFixed(1)}%` }); api.label(c[0], { parent: par, x: i * 1.5, y: c[3] * .9 + .5, size: .45, bg: 'none' }); });
    api.box(7.4, .06, .06, '#f1b646', { parent: par, x: 3, y: 3.6 * .9 * .8 + .4 }); api.label('파레토 · 원인 건수 14 (불량 부품 13)', { parent: par, x: 3, y: 5.2, size: .55 });
    // 불량 분포도 바닥 (3×3) — 데이터는 본문 스크립트가 window.H7 로 넘긴다
    const H = window.H7 || []; const maps = H.map((h, j) => {
      const g = api.group({ x: -10, z: -5.6 }); g.visible = j === 0;
      h.cells.forEach((row, a) => row.forEach((c, b) => { const r = c[0], n = c[1]; const v = Math.min(1, r / .4);
        const col = n < 5 ? '#4a4f63' : '#' + [255, Math.round(240 - 150 * v), Math.round(220 - 200 * v)].map(x => x.toString(16).padStart(2, '0')).join('');
        api.box(1.7, .15 + r * 4, 1.7, col, { parent: g, x: b * 1.9, z: a * 1.6 - 1.6, y: (.15 + r * 4) / 2, tip: `<b>${h.x} ${h.xl[a]} × ${h.y} ${h.yl[b]}</b><br>불량률 ${(r * 100).toFixed(0)}% (n=${n})${n < 5 ? ' · 표본 부족' : ''}` }); }));
      api.label(`불량 분포도 · ${h.name}`, { parent: g, x: 1.9, y: 2.9, z: -1.6, size: .55 }); return g; });
    if (maps.length) hudButtons(stage, H.map(h => h.name), i => { maps.forEach((g, j) => { g.visible = i === j; }); api.render && api.render(); });
    await api.chars([{ key: 'doctor', x: 4, z: 6.5, ry: -.3, pose: 'explain' }, { key: 'haru', x: 2.2, z: 6.8, pose: 'hold' }, { key: 'fruitfly', x: -6, z: -1.6, ry: Math.PI * .8, pose: 'think' }, { key: 'jupanbot', x: 16, z: -3.2, ry: -1.2, pose: 'cheer' }, { key: 'sia', x: 11, z: 5, pose: 'referee' }, { key: 'moa', x: 12.8, z: 5.3, pose: 'hold' }, ...crowd(-15, 6.5)]);
  },

  // 8주차 · 중간 점검 · SMT 전자부품 실장 라인 + 주제 카드 게시판·신호등
  async w08(api, stage) {
    wall(api, { title: 'SMT 실장 라인 · 중간 점검 — 주제 카드 검토', len: 48 });
    processLine(api, [
      { type: 'rack', name: 'PCB 투입', tip: '빈 기판 매거진', w: 2.8, opts: { n: 2, box: '#2e8b57' } },
      { type: 'packer', name: '솔더 인쇄', tip: '스텐실로 납 페이스트를 찍는다', w: 2.6, opts: { color: '#55666a' } },
      { type: 'robot', name: '부품 실장(마운터)', tip: '칩 부품을 집어 기판에 올린다', w: 2.4, ly: 5 },
      { type: 'oven', name: '리플로 오븐', tip: '온도 구간을 지나며 납이 녹아 붙는다', w: 5, opts: { len: 5 } },
      { type: 'gate', name: 'AOI 검사', tip: '자동 광학 검사 · 부품 누락·틀어짐·납땜 불량', w: 2.2, opts: { color: '#5ee39c' } },
      { type: 'packer', name: '포장', tip: '완성 기판 포장', w: 2.6 },
    ], { x0: -19, z: 1.4, colors: ['#2e8b57', '#4a9a6a', '#7bc48f', '#c9d6d8'], speed: .03, items: 12 });
    // 주제 카드 여섯 칸 게시판
    const CELLS = ['01 질문', '02 데이터', '03 방법', '04 산출물', '05 검증·검토', '06 90일 연결'];
    CELLS.forEach((c, i) => { const x = -13 + i * 3.2; api.box(2.8, 1.6, .12, '#f3efe2', { x, y: 3.1, z: -8.75, tip: `<b>주제 카드 ${c}</b>` }); api.label(c, { x, y: 3.1, z: -8.55, size: .45, bg: 'none', color: '#1d1d1d' }); });
    // 신호등 탑
    const L = [['#5ee39c', '초록 · 그대로 간다'], ['#f1b646', '노랑 · 좁혀서 간다'], ['#f0604d', '빨강 · 다시 고른다']];
    api.box(.25, 4, .25, '#3f4a50', { x: 10, z: -5, y: 2 });
    const lamps = L.map((l, i) => api.cyl(.45, .55, l[0], { x: 10, y: 5.6 - i * .62, z: -5, m: { emissive: l[0], emissiveIntensity: .1 }, tip: `<b>${l[1]}</b>` }));
    let on = 1; const sign = api.label('신호등 · 노랑 — 좁혀서 간다', { x: 10, y: 6.9, z: -5, size: .55 });
    const set = i => { on = i; lamps.forEach((m, j) => { m.material.emissiveIntensity = j === i ? 1.1 : .08; }); api.relabel(sign, '신호등 · ' + L[i][1], { size: .55 }); api.render && api.render(); };
    set(1); hudButtons(stage, L.map(l => l[1].split(' · ')[0]), set, 1);
    P.panel(api, { x: 14, z: -2, tip: '검토 화면 · 한 사람 2~3분' });
    await api.chars([{ key: 'doctor', x: 12, z: -3.4, ry: -.8, pose: 'referee' }, { key: 'haru', x: 7.5, z: 6.2, pose: 'hold' }, { key: 'fruitfly', x: -3, z: -5.6, ry: Math.PI, pose: 'think' }, { key: 'jupanbot', x: -1.2, z: -5.8, ry: Math.PI, pose: 'cheer' }, { key: 'sia', x: -10, z: -6, ry: Math.PI, pose: 'referee' }, { key: 'moa', x: 9.2, z: 6.5, pose: 'hold' }, ...crowd(-16, 6.5)]);
  },

  // 9주차 · 시멘트 공장 — 사일로·회전 가마·냉각기·분쇄기·혼합·출하 + SHAP 막대 + 단가별 최적 배합
  async w09(api, stage) {
    wall(api, { title: '시멘트 공장 · 무엇이 강도를 정하고, 얼마에 만들 것인가', len: 50 });
    processLine(api, [
      { type: 'tank', name: '원료 사일로', tip: '석회석·점토 → 성분 CaO·SiO2·Al2O3·Fe2O3 (LSF·SM·AM)', w: 2.6, opts: { r: 1.1, h: 3.4 } },
      { type: 'oven', name: '회전 가마(킬른)', tip: 'kiln_temp · o2_pct — 원료가 나쁜 날 온도를 올려 보상한다(교란)', w: 6, opts: { len: 6, color: '#8a5a3a' } },
      { type: 'freezer', name: '클링커 냉각', tip: 'free_CaO — 반응하지 못하고 남은 석회', w: 3, opts: { len: 3 } },
      { type: 'cutter', name: '분쇄(밀)', tip: 'blaine 분말도 ↔ mill_kwh 분쇄 전력 (상관 0.72) · 3,800 이후 포화', w: 2 },
      { type: 'hopper', name: '석고·슬래그 혼합', tip: 'clinker + gypsum + limestone + slag (+ flyash) = 1', w: 2, opts: { color: '#9aa5aa' } },
      { type: 'tank', name: '출하 사일로', tip: '28일 압축강도 strength_28d — 목표 42.5 + 마진 2.9', w: 2.6, opts: { r: 1, h: 3, color: '#d8dde0' } },
    ], { x0: -19.5, z: 1.2, colors: ['#c9a26a', '#8a5a3a', '#6b6f86', '#c9d6d8'], speed: .03, items: 12 });
    const D = window.D9 || {}; const imp = D.imp2 ? Object.entries(D.imp2).slice(0, 6) : [];
    const g = api.group({ x: -14, z: -7 });
    imp.forEach(([k, v], i) => { const c = k === 'kiln_temp' ? '#f1b646' : k === 'mill_kwh' ? '#9aa5aa' : '#2bb3a8'; api.box(1, v * 4, 1, c, { parent: g, x: i * 1.5, y: v * 2, tip: `<b>${k}</b><br>평균 |SHAP| ${v.toFixed(2)} MPa` }); api.label(k, { parent: g, x: i * 1.5, y: v * 4 + .5, size: .42, bg: 'none' }); });
    api.label('SHAP 중요도 상위 6 (파생 변수 모델)', { parent: g, x: 3.7, y: 5.4, size: .55 });
    const S = D.scen || []; const sg = S.map((r, j) => { const q = api.group({ x: 9, z: -6.5 }); q.visible = j === 0;
      [['클링커', r[1], '#9aa5aa'], ['슬래그', r[2], '#2bb3a8'], ['석회석+석고', r[3] + r[4], '#f1b646']].forEach((m, i) => { api.box(1.3, Math.max(.05, m[1] * 5), 1.3, m[2], { parent: q, x: i * 1.8, y: Math.max(.05, m[1] * 5) / 2, tip: `<b>${m[0]}</b> ${(m[1] * 100).toFixed(1)}%` }); api.label(m[0], { parent: q, x: i * 1.8, y: m[1] * 5 + .6, size: .42, bg: 'none' }); });
      api.label(`슬래그 ${r[0].toLocaleString()}원 → ${r[6].toLocaleString()}원/t`, { parent: q, x: 1.8, y: 5.6, size: .55 }); return q; });
    if (sg.length) hudButtons(stage, S.map(r => '슬래그 ' + (r[0] / 1000) + '천원'), i => { sg.forEach((q, j) => { q.visible = i === j; }); api.render && api.render(); });
    await api.chars([{ key: 'doctor', x: -3, z: 6.4, ry: -.2, pose: 'explain' }, { key: 'haru', x: -4.8, z: 6.6, pose: 'hold' }, { key: 'fruitfly', x: 7, z: -2.6, ry: -.6, pose: 'think' }, { key: 'jupanbot', x: -8, z: -3.2, ry: .6, pose: 'cheer' }, { key: 'sia', x: 12, z: 5.6, pose: 'referee' }, { key: 'moa', x: 13.6, z: 5.9, pose: 'hold' }, ...crowd(-17, 6.5)]);
  },

  // 10주차 · 대형 기어 공장 + 출하 운송 세 갈래(해상·육상·항공)
  async w10(api, stage) {
    wall(api, { title: '대형 기어 공장 · A편 판정·수명 / B편 원가·납기', len: 50 });
    processLine(api, [
      { type: 'hopper', name: '소재(billet)', tip: '재료 등급 — 표준 ×1.0 · 강화 ×1.35 · 프리미엄 ×1.9', w: 2 },
      { type: 'cnc', name: '치형 가공', tip: '가동 속도 — 정상 · 야간 · 급가공', w: 3, ly: 5.2 },
      { type: 'oven', name: '열처리 HT-A·B·C', tip: 'heat_treat_batch — 같은 오븐에서 구운 묶음', w: 4.4, opts: { len: 4.4 } },
      { type: 'gate', name: '출하 검사', tip: 'tooth_wear · roughness · vibration · oil_temp · load_cycles → 양품 · 불량 · 판정불가', w: 2.2, opts: { color: '#f1b646' } },
      { type: 'packer', name: '포장·출하', tip: '계약 납기 21일 · 지연 하루 400만 원 · 상한 3,000만 원 (가상)', w: 2.6 },
    ], { x0: -19, z: 1.2, colors: ['#9aa5aa', '#c9a24a', '#e8d39a', '#dfe6e8'], speed: .03, items: 10, itemShape: 'cyl', onItem: (m, px, k) => {
      if (m.userData.last == null || px < m.userData.last) m.userData.lab = Math.random(); m.userData.last = px; if (k >= 3) m.material = api.mat(m.userData.lab < .55 ? '#5ee39c' : m.userData.lab < .8 ? '#f0604d' : '#f1b646'); } });
    const MODES = [['해상 14일 · 300만', '#3f7fb5', -8], ['육상 7일 · 600만', '#f1b646', 0], ['항공 2일 · 1,500만', '#d672d6', 8]];
    const veh = MODES.map((m, i) => { const v = api.box(1.6, .9, 1, m[1], { x: m[2], z: -6, y: i === 2 ? 2.5 : .6, tip: `<b>${m[0]}</b>` }); api.label(m[0], { x: m[2], y: 4, z: -6, size: .5 }); return v; });
    api.tick(t => veh.forEach((v, i) => { v.position.z = -6 + Math.sin(t * (.4 + i * .5)) * 1.2; }));
    api.label('B편 · 총비용 = 제조 + 재작업 + 운송 + max(0, 지연 × 400만)', { x: 0, y: 7.6, z: -10.5, size: .6, border: '#2bb3a8' });
    await api.chars([{ key: 'doctor', x: 3, z: 6.4, ry: -.3, pose: 'explain' }, { key: 'haru', x: 1.2, z: 6.7, pose: 'hold' }, { key: 'fruitfly', x: -6, z: -2.4, ry: Math.PI * .8, pose: 'think' }, { key: 'jupanbot', x: 11, z: -3, ry: -1, pose: 'cheer' }, { key: 'sia', x: 12, z: 5.6, pose: 'referee' }, { key: 'moa', x: 13.6, z: 5.9, pose: 'hold' }, ...crowd(-17, 6.5)]);
  },

  // 11주차 · 부품 검사실 — 치수·거칠기·초음파·오븐 기록 + 라벨 상자 + 폭 분포
  async w11(api, stage) {
    wall(api, { title: '부품 검사실 · 불량품은 누가 정하나', len: 48 });
    processLine(api, [
      { type: 'rack', name: '로트 입고', tip: '검수 — 수량·외관·서류 (측정값은 남지 않는다)', w: 2.8, opts: { n: 2 } },
      { type: 'gate', name: '치수 측정', tip: '폭 with_mm · 규격(가정) 5.00 ± 0.25 mm', w: 2, opts: { color: '#82b8ff' } },
      { type: 'sensor', name: '초음파(UT)', tip: '비파괴검사 · UT_dB 신호 세기', w: 1.4, opts: { color: '#d672d6' } },
      { type: 'panel', name: '체크리스트 판정', tip: '① 폭 ② 거칠기 ③ 초음파 ④ 오븐 온도 — 어기면 유형 이름', w: 1.6 },
      { type: 'packer', name: '라벨 기록', tip: '기준 판 · 판정자 · 측정값을 같은 줄에', w: 2.6 },
    ], { x0: -17, z: 1.2, colors: ['#9aa5aa', '#c9d6d8', '#dfe6e8', '#5ee39c'], speed: .03, items: 12 });
    [['정상 967', '#5ee39c', 8], ['불량 33', '#f0604d', 12]].forEach(b => { api.box(2.6, 1.6, 2, b[1], { x: b[2], z: 5.4, y: .8, tip: `<b>${b[0]}</b> · 불량품 판정 데이터 1,000개` }); api.label(b[0], { x: b[2], y: 2.4, z: 5.4, size: .5 }); });
    const H = (window.D11 && window.D11.hist) || []; const hg = api.group({ x: -12, z: -7.5 }); const mx = Math.max(1, ...H);
    H.forEach((v, i) => { const x = 4.6 + i * .02, out = x < 4.75 - 1e-9 || x >= 5.25 - 1e-9; api.box(.5, .1 + v / mx * 4, .6, out ? '#f0604d' : '#82b8ff', { parent: hg, x: i * .55, y: (.1 + v / mx * 4) / 2, tip: `폭 ${x.toFixed(2)}~${(x + .02).toFixed(2)} mm · ${v}개` }); });
    api.label('부품 폭 분포 · 빨강 = 가정한 규격 밖 28개 · Cpk 0.69', { parent: hg, x: H.length * .27, y: 5.4, size: .55 });
    await api.chars([{ key: 'doctor', x: -2, z: 6.4, ry: -.2, pose: 'explain' }, { key: 'haru', x: -3.8, z: 6.7, pose: 'hold' }, { key: 'fruitfly', x: 4.6, z: -3, ry: -.6, pose: 'think' }, { key: 'jupanbot', x: 15, z: 2, ry: -1.2, pose: 'cheer' }, { key: 'sia', x: 14, z: 6.2, pose: 'referee' }, { key: 'moa', x: 15.6, z: 6.5, pose: 'hold' }, ...crowd(-17, 6.5)]);
  },

  // 12~14주차 · H빔 라인 (가상 공장 한빛금속) + 문서 게시판
  async w12(api, stage) { return hbeam(api, stage, 12); },
  async w13(api, stage) { return hbeam(api, stage, 13); },
  async w14(api, stage) { return hbeam(api, stage, 14); },
  async w15(api, stage) { return hbeam(api, stage, 15); },

  // 부록 A · 공장 자재창고 = 데이터 창고
  async appA(api, stage) {
    wall(api, { title: '자재창고 — 수업 데이터 세트 보관', len: 40 });
    const S = window.DS || [];
    S.forEach((d, i) => {
      const x = -15 + (i % 6) * 6, z = -4 + Math.floor(i / 6) * 6;
      P.rack(api, { x, z, n: 2, box: d.color || '#2bb3a8', tip: `<b>${d.name}</b><br>${d.desc}` });
      api.box(2.8, .9, 1.4, d.color || '#2bb3a8', { x, z: z + 1.6, y: .45, tip: `<b>${d.name}</b><br>${d.desc}`, href: '#' + d.id });
      api.label(d.short, { x, y: 3.6, z, size: .5 });
    });
    P.forklift(api, { x: 0, z: 7, path: [[-12, 7.5], [12, 7.5]] });
    await api.chars([{ key: 'moa', x: -15, z: 8, pose: 'hold' }, { key: 'sia', x: -13.4, z: 8.2, pose: 'explain' }, { key: 'doctor', x: 14, z: 8, ry: -.5, pose: 'wave' }, { key: 'x3', x: 15.4, z: 8.4 }]);
  },
  // 부록 B · 공무실 프롬프트 공구함
  async appB(api, stage) {
    wall(api, { title: '공무실 — 프롬프트 공구함', len: 40 });
    const S = window.PB || [];
    api.box(26, 1.1, 3.6, '#5a3d2a', { z: -2, tip: '공구 작업대' });
    S.forEach((d, i) => {
      const x = -11.5 + i * (23 / Math.max(1, S.length - 1));
      api.box(1.4, 2 + (i % 3) * .5, .25, d.color || '#82b8ff', { x, z: -2, y: 2.1, tip: `<b>${d.name}</b><br>${d.desc}`, href: '#' + d.id });
      api.label(d.short, { x, y: 4 + (i % 3) * .5, z: -2, size: .45 });
    });
    P.cnc(api, { x: -12, z: 4, tip: '정비 중인 가공기' }); P.robot(api, { x: 12, z: 4, tip: '점검 중인 로봇' });
    await api.chars([{ key: 'haru', x: -6, z: 3.5, pose: 'hold' }, { key: 'jupanbot', x: -3, z: 3.8, pose: 'explain' }, { key: 'fruitfly', x: 3, z: 3.6, pose: 'think' }, { key: 'x1', x: 7, z: 4 }, { key: 'x2', x: 8.6, z: 4.2 }]);
  },
};
