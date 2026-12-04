"""P07 - AI use-case prioritisation for a health system: Monte Carlo value-at-risk (ILLUSTRATIVE assumptions)."""
import sys, os, numpy as np, pandas as pd, duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import matplotlib.pyplot as plt, plotly.graph_objects as go
from kit import theme, dash, xl, readme
from scipy.stats import spearmanr
HERE=os.path.dirname(os.path.abspath(__file__)); SRC="Illustrative planning assumptions for a hypothetical 6-hospital health system (not client data); 10,000 simulated scenarios"
U=pd.DataFrame([
 ("Ambient clinical documentation","Clinical",9.0,14,22,4.0,1.2,9,3),("Prior-authorisation automation","Revenue cycle",6,10,15,2.5,0.6,6,2),
 ("Claim denial prediction","Revenue cycle",4,8,13,1.8,0.5,6,2),("Appointment no-show prediction","Operations",3,5,8,0.8,0.2,4,1),
 ("Sepsis early warning","Clinical",5,12,25,3.5,0.9,12,5),("Radiology triage assist","Clinical",3,6,12,3.0,1.0,12,4),
 ("Patient-access chatbot","Patient experience",1.5,3,6,1.2,0.4,5,2),("Call-centre agent assist","Patient experience",2,4,7,1.0,0.3,5,2),
 ("Readmission risk outreach","Clinical",3,7,14,1.5,0.6,8,3),("Staffing and shift optimisation","Operations",4,9,16,2.0,0.5,8,3),
 ("Supply-chain demand forecasting","Operations",2.5,6,10,1.2,0.3,6,2),("Coding and CDI assist","Revenue cycle",4,8,13,1.5,0.5,6,2)],
 columns=['usecase','domain','value_low','value_mode','value_high','build_cost','run_cost','months','risk'])
U['ease']=(6-U.risk)+(12-U.months)/3
rng=np.random.default_rng(42); N=10000; DF=sum(1/1.08**t for t in (1,2,3)); rows=[]; drv={}
for _,u in U.iterrows():
    v=rng.triangular(u.value_low,u.value_mode,u.value_high,N); c=u.build_cost*rng.uniform(.7,1.3,N); ad=rng.uniform(.5,1,N); ok=rng.random(N)<(0.95-0.1*(u.risk-1))
    npv=np.where(ok,v*ad*DF,0)-c-u.run_cost*DF; rows.append(pd.DataFrame({'sim':np.arange(N),'usecase':u.usecase,'domain':u.domain,'npv':npv})); drv[u.usecase]=(v,c,ad,ok.astype(int),npv)
S=pd.concat(rows,ignore_index=True)
con=duckdb.connect(); con.register('sims',S); Q=open(os.path.join(HERE,'queries.sql')).read().split('-- name: top5_stability')
sm=con.sql(Q[0].split('\n',2)[2]).df(); st=con.sql(Q[1].split('\n',1)[1]).df(); R=sm.merge(st,on='usecase').merge(U[['usecase','risk','months','ease','build_cost']],on='usecase'); R['rank']=np.arange(1,len(R)+1)
print(R[['usecase','expected_npv_m','p10_m','prob_positive_pct','top5_pct','rank']].to_string())
top5=R.head(5); tot=top5.expected_npv_m.sum(); cost5=top5.build_cost.sum(); 
# sensitivity on the top-ranked use case and overall
names=['value','build cost','adoption','delivery success']; sens=pd.DataFrame({n:[abs(spearmanr(np.concatenate([drv[u][i] for u in U.usecase]),np.concatenate([drv[u][4] for u in U.usecase])).statistic)] for i,n in enumerate(names)}).T.rename(columns={0:'rank_correlation'}).sort_values('rank_correlation',ascending=False); print(sens)
R.to_csv(os.path.join(HERE,'data','use_case_ranking.csv'),index=False); U.to_csv(os.path.join(HERE,'data','assumptions.csv'),index=False); sens.reset_index(names='driver').to_csv(os.path.join(HERE,'data','sensitivity.csv'),index=False)
S.groupby('usecase').npv.describe().round(2).reset_index().to_csv(os.path.join(HERE,'data','sim_distribution.csv'),index=False)
dc={'Clinical':theme.NAVY,'Revenue cycle':theme.BLUE,'Operations':theme.TEAL,'Patient experience':theme.AMBER}
# charts
fig,ax=plt.subplots(figsize=(8.5,5.4)); rr=R.iloc[::-1]; ax.barh(rr.usecase,rr.expected_npv_m,color=[dc[d] for d in rr.domain]); ax.errorbar(rr.expected_npv_m,range(len(rr)),xerr=[rr.expected_npv_m-rr.p10_m,rr.p90_m-rr.expected_npv_m],fmt='none',ecolor=theme.GREY,capsize=3); ax.axvline(0,color='black',lw=.8); ax.set_xlabel("3-year net value, $M (bar = expected, whisker = P10 to P90)")
theme.titled(fig,f"Five use cases deliver about ${tot:.0f}M of expected 3-year net value, led by documentation and revenue-cycle automation","Expected 3-year net value per use case (illustrative assumptions)",SRC); theme.save(fig,os.path.join(HERE,'charts','01_ranking.png'))
fig,ax=plt.subplots(figsize=(8.5,5.2)); ax.scatter(R.ease,R.expected_npv_m,s=R.build_cost*120,c=[dc[d] for d in R.domain],alpha=.85)
for _,r_ in R.iterrows(): ax.annotate(r_.usecase,(r_.ease,r_.expected_npv_m),fontsize=7.5,xytext=(5,4),textcoords='offset points')
ax.axhline(R.expected_npv_m.median(),color=theme.GREY,ls=':'); ax.axvline(R.ease.median(),color=theme.GREY,ls=':'); ax.set_xlabel("Ease of delivery (higher = faster and lower risk)"); ax.set_ylabel("Expected 3-year net value ($M)")
theme.titled(fig,"Start with the high-value, easy-to-deliver use cases in the top right","Value versus ease of delivery; bubble size = build cost",SRC); theme.save(fig,os.path.join(HERE,'charts','02_value_vs_ease.png'))
fig,ax=plt.subplots(figsize=(8.5,4.8)); ax.barh(rr.usecase,rr.prob_positive_pct,color=theme.BLUE); ax.set_xlabel("Probability the use case pays back within 3 years (%)"); ax.set_xlim(0,100)
theme.titled(fig,f"Odds of payback range from {R.prob_positive_pct.min():.0f}% to {R.prob_positive_pct.max():.0f}% across the 12 use cases","Share of 10,000 scenarios with positive 3-year net value",SRC); theme.save(fig,os.path.join(HERE,'charts','03_payback_odds.png'))
# dashboard
f1=go.Figure(go.Bar(y=rr.usecase,x=rr.expected_npv_m,orientation='h',marker_color=[dc[d] for d in rr.domain])); f1.update_xaxes(title="Expected 3-yr net value $M")
f2=go.Figure(go.Scatter(x=R.ease,y=R.expected_npv_m,mode='markers+text',text=R.usecase,textposition='top right',marker=dict(size=R.build_cost*10,color=[dc[d] for d in R.domain]))); f2.update_xaxes(title="Ease"); f2.update_yaxes(title="Expected net value $M")
f3=go.Figure(go.Bar(y=rr.usecase,x=rr.prob_positive_pct,orientation='h',marker_color=theme.BLUE)); f3.update_xaxes(title="Probability positive %")
dash.page(os.path.join(HERE,'dashboard.html'),"AI Use-Case Portfolio: Where to Invest First",f"The top five use cases carry ${tot:.0f}M expected 3-year net value for ${cost5:.1f}M build cost. (Illustrative assumptions.)",
 [("Top-5 expected net value",f"${tot:.0f}M","3 years"),("Top-5 build cost",f"${cost5:.1f}M",""),("Best payback odds",f"{R.prob_positive_pct.max():.0f}%",R.sort_values('prob_positive_pct').iloc[-1].usecase),("Use cases assessed","12","4 domains")],
 [("Expected net value by use case",f1,1),("Value vs ease",f2,1),("Probability of payback",f3,1)],
 ["Fund the top-five use cases first and stage-gate the rest.","Pilot high-risk clinical use cases (sepsis, radiology) only with a clinical champion and validation plan.","Replace illustrative assumptions with client estimates before committing budget."],SRC)
n=len(R); xl.build(os.path.join(HERE,'excel','P07_Executive_Dashboard.xlsx'),"AI use-case prioritisation","Formula-driven KPIs over simulated use-case results (illustrative).",
 [("Use cases",f"=COUNTA(Ranking!A2:A{n+1})","0"),("Top-5 expected net value ($M)",f'=SUMIFS(Ranking!C2:C{n+1},Ranking!K2:K{n+1},"<=5")',"0.0"),("Top-5 build cost ($M)",f'=SUMIFS(Ranking!L2:L{n+1},Ranking!K2:K{n+1},"<=5")',"0.0"),("Best payback odds (%)",f"=MAX(Ranking!F2:F{n+1})","0"),("Total expected value, all ($M)",f"=SUM(Ranking!C2:C{n+1})","0.0")],
 {"Ranking":R[['usecase','domain','expected_npv_m','p10_m','p90_m','prob_positive_pct','top5_pct','risk','months','ease','rank','build_cost']].assign(_=0).drop(columns='_')[['usecase','domain','expected_npv_m','p10_m','p90_m','prob_positive_pct','top5_pct','risk','months','ease','rank','build_cost']]},
 [dict(table="Ranking",type="bar",cat="usecase",vals=["expected_npv_m"],title="Expected 3-year net value ($M)",anchor="B10",w=760,h=360)],
 ["Fund the top five first.","Stage-gate risky clinical pilots.","Replace placeholders with client data."],SRC)
xl.pivot_workbook(os.path.join(HERE,'excel','P07_Pivot_Analysis.xlsx'),R[['domain','usecase','expected_npv_m','build_cost','prob_positive_pct']],[
  dict(name="Expected net value by domain",rows=["domain"],cols=[],data=[("expected_npv_m","sum")],row=0,col=0),
  dict(name="Build cost by domain",rows=["domain"],cols=[],data=[("build_cost","sum")],row=10,col=0),
  dict(name="Average payback odds by domain",rows=["domain"],cols=[],data=[("prob_positive_pct","avg")],row=20,col=0)])
best=R.iloc[0]; safest=R.sort_values(['prob_positive_pct','expected_npv_m'],ascending=False).iloc[0]
readme.write(os.path.join(HERE,'README.md'),"AI use-case portfolio: where should a health system invest first?",
 f"**Fund five use cases first: they carry about ${tot:.0f}M of expected 3-year net value for ${cost5:.1f}M of build cost.** The top ranked is {best.usecase} (${best.expected_npv_m:.1f}M expected, {best.prob_positive_pct:.0f}% chance of payback).",
 [f"**Top five by expected value:** "+", ".join(top5.usecase)+".",
  f"**Safest bet:** {safest.usecase} pays back in {safest.prob_positive_pct:.0f}% of scenarios.",
  f"**High potential but high risk:** Sepsis early warning ranks #{int(R[R.usecase=='Sepsis early warning']['rank'].iloc[0])} with a {R[R.usecase=='Sepsis early warning'].prob_positive_pct.iloc[0]:.0f}% payback chance; the downside is large if delivery fails.",
  f"**What moves the answer most:** {sens.index[0]} (rank correlation {sens.iloc[0,0]:.2f}), then {sens.index[1]}."],
 ["Fund the top five first and stage-gate the rest.","Pilot high-risk clinical use cases only with a clinical champion and a validation plan.","Replace the illustrative assumptions with client estimates before committing budget."],
 "1. Define 12 candidate use cases with low / likely / high value, build cost, run cost, timeline and delivery risk.\n2. Simulate 10,000 scenarios per use case (value, cost, adoption, delivery success), discounting at 8%.\n3. Summarise expected value, P10/P90, payback odds and top-5 stability with SQL (DuckDB).\n4. Run a rank-correlation sensitivity to see which assumptions matter (see `ML_EXPLAINED.md`).",
 SRC,[("analysis.py","Pipeline"),("queries.sql","SQL summaries"),("ML_EXPLAINED.md","Plain-English guide + interview Q&A"),("dashboard.html","Interactive dashboard"),("charts/","Three charts"),("excel/","Formula dashboard + native PivotTables"),("data/","Assumptions and outputs")],
 "pip install pandas numpy scipy matplotlib plotly xlsxwriter duckdb\npython analysis.py",synthetic=True,
 caveat="Every input is an illustrative planning assumption, not client or industry data. The value is the method; replace the inputs to use it.")
print("DONE")
