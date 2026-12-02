"""Interactive reflection and hypothetical energy lab, based on the supplied essay."""
import csv
import io
import json
from html import escape

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from models import energy_estimate, impulse_estimate, weighted_design_score, sha256_text

st.set_page_config(page_title="걸음의 에너지 | 우로보로스", page_icon="⚡", layout="wide")
st.markdown("""<style>
.block-container{max-width:1180px;padding-top:2.4rem;padding-bottom:3rem}
html,body,[data-testid=stMarkdownContainer] p{font-size:16px;line-height:1.8}
h1{letter-spacing:-.06em!important;font-weight:800!important} h2,h3{letter-spacing:-.035em}
.eyebrow{font-size:14px;letter-spacing:.14em;color:#087f72;font-weight:750;margin-bottom:1rem}
.hero{background:#122f38;color:#f3fbf9;padding:2.3rem 2.5rem;border-radius:24px;margin-bottom:1.6rem;position:relative;overflow:hidden}
.hero h1{color:#f3fbf9;font-size:clamp(2.4rem,5vw,4.3rem);line-height:1.18;margin:0 0 1rem}
.hero p{color:#c4d9d8;max-width:660px;margin:0}.hero .eyebrow{color:#8de2c5}
.tag{font-size:14px;color:#b9ddcf;border:1px solid #47666b;border-radius:30px;padding:.3rem .8rem;display:inline-block;margin-top:1.3rem}
.small-label{font-size:14px;color:#5b737a;font-weight:650;letter-spacing:.04em}
.insight{border-left:3px solid #119780;padding:.6rem 1.2rem;background:#edf7f3;border-radius:0 12px 12px 0;margin:1rem 0}
.process{display:flex;gap:8px;flex-wrap:wrap;margin:1.4rem 0}.process span{flex:1;min-width:120px;padding:1rem;background:#edf4f3;border-radius:12px;text-align:center;font-weight:650}
div[data-testid=stMetric]{padding:1rem 1.2rem;background:#edf4f3;border:1px solid #dfeae7;border-radius:16px}
div[data-testid=stMetricValue]{font-variant-numeric:tabular-nums}
div.stButton>button,div.stDownloadButton>button{border-radius:10px;transition:transform .18s ease,background .18s ease}
div.stButton>button:hover{transform:translateY(-2px)}
div[data-testid=stRadio] [role=radiogroup]{gap:.55rem;flex-wrap:wrap}
div[data-testid=stRadio] label{padding:.35rem .8rem;border-radius:9px}
.timeline{display:grid;grid-template-columns:repeat(4,1fr);gap:1rem;margin:1.5rem 0}
.timeline article{border-top:3px solid #1a887a;padding:1rem 0}.timeline h3{font-size:1.15rem}
.quote{font-size:1.35rem;line-height:1.8;font-weight:650;margin:1rem 0;color:#173f47}
@media(max-width:700px){.block-container{padding:1rem}.hero{padding:1.5rem}.timeline{grid-template-columns:1fr 1fr}}
@media(prefers-reduced-motion:reduce){*{transition:none!important;animation:none!important}}
</style>""", unsafe_allow_html=True)

st.markdown('<div class="eyebrow">OUROBOROS / BIG IDEA</div>', unsafe_allow_html=True)
section = st.radio("탐색", ["탐구", "실험", "설계", "원리", "보안", "성찰"], horizontal=True, label_visibility="collapsed", key="section")

def chart_style(fig, height=330):
    fig.update_layout(height=height, margin=dict(l=12,r=12,t=30,b=24),
                      font=dict(family="sans-serif",size=14,color="#223c44"),
                      paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                      colorway=["#087f72","#e9a13b","#5784ba"],
                      legend=dict(orientation="h",y=-.2),hovermode="x unified")
    fig.update_xaxes(gridcolor="#e6eeee",zeroline=False)
    fig.update_yaxes(gridcolor="#e6eeee",zeroline=False)
    return fig

def insight(text):
    st.markdown(f'<div class="insight">{escape(text)}</div>',unsafe_allow_html=True)

def keep_reflection(key):
    st.session_state.setdefault("saved_reflection", {})[key] = st.session_state[key]

if section == "탐구":
    st.markdown('''<div class="hero"><div class="eyebrow">ENERGY IN EVERY STEP</div>
    <h1>걸음은 움직임이 되고,<br>움직임은 에너지가 된다.</h1>
    <p>발걸음으로 전기를 만들 수 있을까? 에너지 하베스팅 신발을 구상하며 마주한 물리, 설계, 협업의 질문을 따라가 보세요.</p>
    <span class="tag">우로보로스의 탐구 기록</span></div>''',unsafe_allow_html=True)
    a,b=st.columns([1.25,1],gap="large")
    with a:
        st.subheader("하나의 신발에서 시작된 질문")
        st.write("친환경 스마트팜으로 시작한 아이디어는 회의와 검토를 거쳐 에너지 하베스팅 신발로 바뀌었다. 팀은 발걸음으로 공기를 압축하고, 그 흐름으로 터빈을 돌려 전기를 얻는 구조를 구상하였다.")
        st.write("운동화와 부츠를 비교하고, 터빈 형상과 내부 부품의 내구성을 고민하였다. 발표 준비 과정에서는 발전량 계산을 반복 검토하며 공식의 가정과 설명의 정확성이 중요하다는 점을 배웠다.")
        insight("핵심 질문: 전기를 얼마나 만들 수 있는가와 함께, 편하게 걸을 수 있는가를 확인해야 한다.")
    with b:
        with st.container(border=True):
            st.markdown('<div class="small-label">탐구의 범위</div>',unsafe_allow_html=True)
            st.markdown("**기록에서 확인**\n\n주제 선정, 구조 구상, SWOT 비교, 계산 검토, 발표와 성찰")
            st.markdown("**앞으로 확인**\n\n실제 발전량, 착용감, 내구성, 무게 증가, 보행에 필요한 에너지")
            st.caption("소감문에는 측정 데이터와 완성 시제품의 검증 결과가 포함되어 있지 않습니다.")
    st.markdown('''<div class="timeline"><article><h3>발견</h3><p>일상적인 걸음에서 회수할 수 있는 에너지 찾기</p></article>
    <article><h3>구상</h3><p>공기 흐름, 터빈, 발전기의 연결 설계</p></article>
    <article><h3>검토</h3><p>계산의 대상과 가정, 신발 형태의 선택</p></article>
    <article><h3>확장</h3><p>백팩과 웨어러블 보안으로 이어진 질문</p></article></div>''',unsafe_allow_html=True)
    st.caption("제공된 빅아이디어 활동 소감문을 바탕으로 재구성한 인터랙티브 보고서입니다.")

elif section == "실험":
    st.title("나의 걸음, 어느 정도의 에너지일까?")
    st.write("가정값을 바꾸면서 걸음 수와 변환 효율이 발전량에 미치는 영향을 비교해 보세요.")
    st.info("가정 기반 계산입니다. 신발의 실제 성능이나 측정 결과가 아닙니다. 걸음당 에너지는 발걸음 전체가 아니라 장치에 입력되는 기계적 에너지입니다.")
    control,result=st.columns([.85,1.65],gap="large")
    with control:
        with st.container(border=True):
            steps=st.slider("걸음 수",0,20000,6000,100,key="steps")
            per_step=st.slider("걸음당 입력 에너지 (J)",0.0,5.0,0.5,0.1,key="per_step")
            efficiency=st.slider("전체 변환 효율 (%)",0,100,20,1,key="efficiency")
            minutes=st.slider("보행 시간 (분)",1,240,60,1,key="minutes")
    e=energy_estimate(steps,per_step,efficiency,minutes)
    with result:
        c1,c2,c3=st.columns(3)
        c1.metric("전기 에너지",f"{e['electrical_wh']:.3f} Wh")
        c2.metric("평균 전력",f"{e['average_power_w']:.3f} W")
        c3.metric("회수 에너지",f"{e['electrical_j']:,.0f} J")
        x=list(range(0,20001,200))
        fig=go.Figure()
        for factor,label,dash in [(max(0,efficiency-10),"효율 −10%p","dot"),(efficiency,"현재 설정","solid"),(min(100,efficiency+10),"효율 +10%p","dash")]:
            fig.add_trace(go.Scatter(x=x,y=[energy_estimate(n,per_step,factor,minutes)['electrical_wh'] for n in x],name=label,line=dict(dash=dash,width=3 if label=="현재 설정" else 1.5)))
        fig.add_trace(go.Scatter(x=[steps],y=[e['electrical_wh']],mode="markers",name="선택한 걸음",marker=dict(size=12,color="#e9a13b")))
        fig.update_layout(xaxis_title="걸음 수",yaxis_title="전기 에너지 (Wh)")
        st.plotly_chart(chart_style(fig),use_container_width=True,key="energy_plot")
        st.caption("그래프를 드래그해 확대하거나 범례를 눌러 비교 곡선을 숨길 수 있습니다.")
    with st.expander("계산식"):
        st.latex(r"E_{electric}=N\times E_{step}\times\eta,\quad E_{Wh}=E_J/3600")
        st.latex(r"P_{avg}=E_J/(60t_{minutes})")
        st.write("전체 효율에는 터빈, 발전기, 정류와 저장 과정의 손실을 포함한다고 가정합니다. 실제로는 보행 속도에 따라 입력 에너지와 효율도 변할 수 있습니다. 이 모델은 그러한 의존성을 계산하지 않습니다.")
    target=st.number_input("비교할 기기의 평균 소비 전력 (mW)",min_value=1.0,max_value=100000.0,value=10.0,step=1.0)
    hours=e['electrical_wh']/(target/1000)
    insight(f"설정한 기기를 이론적으로 약 {hours:.2f}시간 작동시킬 에너지입니다. 추가 방전 손실과 기기의 순간 소비 전력은 반영하지 않았습니다.")
    export={"kind":"hypothetical_not_measured","steps":steps,"input_j_per_step":per_step,"efficiency_percent":efficiency,"minutes":minutes,**e}
    buf=io.StringIO();writer=csv.DictWriter(buf,fieldnames=list(export));writer.writeheader();writer.writerow(export)
    st.download_button("저장",buf.getvalue().encode("utf-8-sig"),"energy_scenario.csv","text/csv")

elif section == "설계":
    st.title("운동화일까, 부츠일까?")
    st.write("원문에서는 SWOT 분석을 거쳐 운동화를 선택하였다. 이번에는 직접 기준의 중요도와 평가 점수를 바꾸어 판단해 보세요.")
    st.caption("아래 초기 점수는 비교 방법을 보여주기 위한 예시입니다. 원문의 측정값이나 실제 신발의 성능 평가가 아닙니다.")
    criteria=["착용감","공간","내구성","가벼움"]
    weights={};shoe={};boot={}
    col1,col2,col3=st.columns(3)
    for col,title in zip([col1,col2,col3],["중요도","운동화","부츠"]):
        with col:st.subheader(title)
    for i,c in enumerate(criteria):
        with col1:weights[c]=st.slider(c,0,5,[5,3,3,4][i],key=f"weight_{i}")
        with col2:shoe[c]=st.slider(c,0,5,[4,2,3,4][i],key=f"shoe_{i}")
        with col3:boot[c]=st.slider(c,0,5,[2,4,4,2][i],key=f"boot_{i}")
    if sum(weights.values())==0:
        st.warning("비교하려면 하나 이상의 중요도를 1 이상으로 설정해 주세요.")
    else:
        s=weighted_design_score(shoe,weights);b=weighted_design_score(boot,weights)
        c1,c2=st.columns(2);c1.metric("운동화",f"{s:.2f} / 5");c2.metric("부츠",f"{b:.2f} / 5")
        fig=go.Figure()
        for name,values in [("운동화",shoe),("부츠",boot)]:
            fig.add_trace(go.Scatterpolar(r=list(values.values())+[next(iter(values.values()))],theta=criteria+[criteria[0]],fill="toself",name=name))
        fig.update_layout(polar=dict(radialaxis=dict(visible=True,range=[0,5])))
        st.plotly_chart(chart_style(fig),use_container_width=True)
        insight("두 선택의 가중 점수가 같습니다. 추가 기준이나 실제 시험이 필요합니다." if abs(s-b)<1e-9 else f"현재 판단 기준에서는 {'운동화' if s>b else '부츠'}의 점수가 높습니다. 실제 착용 시험과 구조 시험으로 이 판단을 확인해야 합니다.")
    with st.expander("SWOT 질문"):
        st.markdown("**강점** — 사용자가 얻는 이점은 무엇인가?\n\n**약점** — 무게, 소음, 내부 공간에 어떤 부담이 있는가?\n\n**기회** — 저전력 센서나 일상 보행에 활용할 수 있는가?\n\n**위협** — 마모, 누설, 불편함으로 사용을 중단할 가능성은 없는가?")

elif section == "원리":
    st.title("발걸음에서 전기까지")
    st.markdown('<div class="process"><span>발걸음</span><span>공기 압축</span><span>터빈 회전</span><span>전자기 유도</span><span>에너지 저장</span></div>',unsafe_allow_html=True)
    stage=st.select_slider("단계",options=["발걸음","공기 압축","터빈 회전","전자기 유도","에너지 저장"])
    explanations={
        "발걸음":"착지와 발의 변형 과정에서 장치에 기계적 에너지가 전달됩니다. 사람이 소모하는 전체 에너지가 모두 발전에 사용되는 것은 아닙니다.",
        "공기 압축":"압력 차로 공기를 이동시키는 구조를 생각할 수 있습니다. 압력, 유량, 누설을 함께 측정해야 전달되는 에너지를 알 수 있습니다.",
        "터빈 회전":"공기의 에너지 일부를 회전 운동으로 바꿉니다. 원문에서는 나선형 형상과 연결부를 구상했지만, 특정 형상의 우수성을 실험으로 입증한 것은 아닙니다.",
        "전자기 유도":"코일을 통과하는 자기선속이 시간에 따라 변하면 기전력이 생깁니다. 실제 전력에는 회전 속도, 코일, 자석, 부하 등 추가 정보가 필요합니다.",
        "에너지 저장":"정류 및 전압 조절, 저장 장치가 필요합니다. 각 단계의 손실을 반영해야 실제 이용 가능한 에너지를 판단할 수 있습니다."}
    insight(explanations[stage])
    st.divider();st.subheader("발표에서 다시 생각한 충격량")
    st.write("질량과 속도는 같은 대상을 기준으로 해야 합니다. 몸 전체의 질량에 발의 속도를 곧바로 대입하면 모델의 의미가 달라집니다. 아래는 일정한 질량의 한 물체가 한 축을 따라 움직이는 단순 모델입니다.")
    a,b,c,d=st.columns(4)
    with a:mass=st.number_input("대상의 질량 (kg)",min_value=0.1,max_value=200.0,value=1.0)
    with b:vi=st.number_input("처음 속도 (m/s)",min_value=-20.0,max_value=20.0,value=-2.0)
    with c:vf=st.number_input("나중 속도 (m/s)",min_value=-20.0,max_value=20.0,value=0.0)
    with d:duration=st.number_input("시간 간격 (s)",min_value=0.001,max_value=10.0,value=0.1,format="%.3f")
    imp=impulse_estimate(mass,vi,vf,duration)
    a,b=st.columns(2);a.metric("충격량",f"{imp['impulse_ns']:+.2f} N·s");b.metric("평균 알짜힘",f"{imp['average_force_n']:+.2f} N")
    st.latex(r"I=\Delta p=m(v_f-v_i),\qquad F_{net,avg}=I/\Delta t")
    st.caption("양수와 음수는 선택한 축의 방향을 뜻합니다. 평균 알짜힘은 발과 지면 사이의 접촉력 자체와 다르며, 충격량만으로 발전량을 계산할 수 없습니다.")
    with st.expander("다음 검증"):
        st.write("압력과 유량, 회전 속도, 부하 전압과 전류를 같은 시간축에서 측정하고 각 단계의 손실을 분석해야 합니다. 원문이 소개한 보행 백팩 연구는 확장 아이디어이며, 신발의 발전 성능을 입증하는 데이터가 아닙니다.")

elif section == "보안":
    st.title("에너지를 연결할 때, 데이터도 보호하기")
    st.write("신발이 웨어러블 기기가 된다면 걸음 수와 발전량을 다룰 수 있습니다. 정보보안 진로와 연결해, 무엇을 수집하고 누구에게 허용할지부터 생각해 봅니다.")
    scenario=st.selectbox("상황",["데이터 전송","의심스러운 연결","감염 의심"])
    responses={
        "데이터 전송":("기밀성과 인증","검증된 암호화 통신으로 전송 내용을 보호하고, 연결 상대의 신원을 확인합니다. 필요한 정보만 수집하고 기기별 권한을 제한합니다."),
        "의심스러운 연결":("탐지와 접근 제한","예상하지 못한 접속이나 전송 패턴을 확인하고 권한을 제한합니다. 격리는 연결 범위를 제한하는 조치이며, 프로그램을 격리 환경에서 실행하는 샌드박싱과 구분됩니다."),
        "감염 의심":("연결 차단과 복구","의심 기기의 통신을 제한하고, 검증된 업데이트와 키 교체 등 복구 절차를 적용합니다. 연결을 끊는 것만으로 감염 자체가 제거되는 것은 아닙니다.")}
    heading,body=responses[scenario];st.subheader(heading);insight(body)
    st.divider();st.subheader("한 글자를 바꾸면 해시는?")
    a,b=st.columns(2)
    with a:original=st.text_input("원본",value="steps=6000;energy=600J")
    with b:changed=st.text_input("비교",value="steps=6001;energy=600J")
    with a:st.code(sha256_text(original),language=None)
    with b:st.code(sha256_text(changed),language=None)
    if original==changed:st.success("두 입력이 같아 해시도 같습니다.")
    else:st.info("입력이 달라 해시도 달라집니다. 해시는 내용을 숨기거나 원문으로 복호화하는 암호화가 아닙니다.")
    st.caption("일반 해시만으로는 공격자의 위조를 막을 수 없습니다. 신뢰할 기준값, 인증된 통신, MAC 또는 전자서명 등 맥락에 맞는 수단이 필요합니다. 블록체인은 필수 조건이 아닙니다.")
    st.markdown("**설계 원칙**\n\n최소 수집 · 최소 권한 · 인증된 통신 · 검증된 업데이트 · 복구 가능성")
    st.caption("이 화면은 방어 개념을 설명하는 체험이며, 실제 기기의 보안 진단이나 악성코드 탐지 기능은 아닙니다.")

else:
    st.title("만드는 과정에서 배운 것")
    st.markdown('<div class="quote">공식을 알고 있다는 것과,<br>그 공식을 설명할 수 있다는 것은 달랐다.</div>',unsafe_allow_html=True)
    st.caption("소감문의 핵심 내용을 재구성한 문장입니다.")
    topic=st.selectbox("주제",["이해","협업","계획","확장"])
    reflections={
        "이해":("설명할 수 있는 수준까지","발표에서 충격량의 대상과 질량·무게의 차이를 충분히 설명하지 못한 경험을 돌아보았다. 계산 결과뿐 아니라 사용한 가정과 물리량의 의미를 검증하는 습관이 필요하다고 느꼈다."),
        "협업":("혼자 잘하는 것에서 함께 완성하는 것으로","초기에는 계획서 작성을 많이 맡았지만, 이후에는 보고서의 부분별 역할을 나누고 검토와 피드백을 진행하였다. 조장의 역할을 직접 일을 많이 하는 것뿐 아니라 팀원의 역량을 끌어내는 일로 이해하게 되었다."),
        "계획":("회의에도 설계가 필요하다","공지 전달이 늦거나 회의의 논제가 뚜렷하지 않았던 점을 성찰하였다. 회의의 필요성, 결정할 문제, 역할과 일정을 미리 정하는 것이 다음 활동의 개선 과제가 되었다."),
        "확장":("신발 밖으로 이어진 질문","보행 에너지 수확을 백팩에 적용한 문헌을 접하며 장치를 배치하는 위치 자체도 설계 변수임을 알게 되었다. 이후 웨어러블 IoT의 데이터 보호와 기기 격리 문제로 관심을 확장하였다.")}
    title,body=reflections[topic];st.subheader(title);st.write(body)
    st.subheader("다음 탐구 체크리스트")
    saved=st.session_state.setdefault("saved_reflection",{})
    checks=[st.checkbox(t,key=f"check_{i}",value=saved.get(f"check_{i}",False),on_change=keep_reflection,args=(f"check_{i}",)) for i,t in enumerate(["계산 대상과 단위를 명확히 정했는가?","측정값과 가정값을 구분했는가?","발전량과 착용 부담을 함께 비교했는가?","팀의 역할과 일정이 공유되어 있는가?","수집 데이터와 접근 권한을 최소화했는가?"])]
    st.progress(sum(checks)/len(checks),text=f"{sum(checks)} / {len(checks)} 확인")
    note=st.text_area("나의 다음 질문",placeholder="다음 실험에서 확인하고 싶은 것은 무엇인가요?",key="reflection_note",value=saved.get("reflection_note",""),on_change=keep_reflection,args=("reflection_note",))
    st.download_button("저장",json.dumps({"topic":topic,"checks":checks,"note":note},ensure_ascii=False,indent=2),"reflection.json","application/json")
    st.caption("작성 내용은 이 세션에서만 유지됩니다. 저장 버튼으로 내려받을 수 있습니다.")

st.divider()
st.caption("OUROBOROS · 에너지 하베스팅 신발 탐구 | 제공된 활동 소감문 기반")
with st.expander("자료"):
    st.markdown("기초 자료: 사용자가 제공한 빅아이디어 활동 소감문. 원본 문서와 학번은 이 앱에 포함하지 않았습니다.")
    st.write("탐구 경험은 소감문을 바탕으로 요약하였습니다. 계산기, 비교 점수, 보안 체험은 이해를 돕기 위해 추가한 교육용 요소입니다. 원문의 문헌 수치를 이 프로젝트의 실험 결과로 사용하지 않았습니다.")
    st.markdown("개념 정리: 충격량과 에너지의 구분, 해시와 암호화의 구분, 네트워크 격리와 샌드박싱의 구분을 반영하였습니다.")
