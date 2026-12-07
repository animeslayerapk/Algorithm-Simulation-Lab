import random
import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Algorithm Simulation Lab", page_icon="🧭", layout="wide")
st.title("🧭 Algorithm Simulation Lab")
st.caption("An interactive algorithm-learning simulator with step-by-step state, comparisons, and complexity explanations.")

SORTS = {
    "Bubble Sort": {"best":"O(n)","average":"O(n²)","worst":"O(n²)","space":"O(1)","idea":"Repeatedly compare neighboring values and swap them when they are out of order."},
    "Selection Sort": {"best":"O(n²)","average":"O(n²)","worst":"O(n²)","space":"O(1)","idea":"Find the smallest remaining value and move it to the next sorted position."},
    "Insertion Sort": {"best":"O(n)","average":"O(n²)","worst":"O(n²)","space":"O(1)","idea":"Grow a sorted prefix by inserting each next value into its correct position."},
}

def make_steps(values, algorithm):
    a=list(values); steps=[{"array":a.copy(),"active":[],"message":"Initial array","comparisons":0,"writes":0}]; comps=writes=0; n=len(a)
    if algorithm=="Bubble Sort":
        for end in range(n-1,0,-1):
            swapped=False
            for j in range(end):
                comps+=1
                did_swap = a[j] > a[j+1]
                if did_swap: a[j],a[j+1]=a[j+1],a[j]; writes+=2; swapped=True
                steps.append({"array":a.copy(),"active":[j,j+1],"message":f"Compare positions {j} and {j+1}" + ("; swap" if did_swap else "; keep order"),"comparisons":comps,"writes":writes})
            if not swapped: break
    elif algorithm=="Selection Sort":
        for i in range(n-1):
            m=i
            for j in range(i+1,n):
                comps+=1
                if a[j]<a[m]: m=j
                steps.append({"array":a.copy(),"active":[m,j],"message":f"Scan position {j}; current minimum is at {m}","comparisons":comps,"writes":writes})
            if m!=i: a[i],a[m]=a[m],a[i]; writes+=2
            steps.append({"array":a.copy(),"active":[i,m],"message":f"Place minimum at sorted position {i}","comparisons":comps,"writes":writes})
    else:
        for i in range(1,n):
            key=a[i]; j=i-1
            while j>=0 and a[j]>key:
                comps+=1; a[j+1]=a[j]; writes+=1
                steps.append({"array":a.copy(),"active":[j,j+1],"message":f"Shift {a[j]} one position right", "comparisons":comps,"writes":writes})
                j-=1
            if j>=0: comps+=1
            a[j+1]=key; writes+=1
            steps.append({"array":a.copy(),"active":[j+1,i],"message":f"Insert {key} at position {j+1}","comparisons":comps,"writes":writes})
    steps.append({"array":a.copy(),"active":list(range(n)),"message":"Finished: array is sorted","comparisons":comps,"writes":writes})
    return steps

with st.sidebar:
    st.header("Simulation setup")
    algorithm=st.selectbox("Algorithm",list(SORTS))
    source=st.radio("Input values",["Generate random array","Enter values"])
    if source=="Generate random array":
        n=st.slider("Array length",5,25,10)
        seed=st.number_input("Random seed",0,9999,18)
        rng=random.Random(int(seed)); values=[rng.randint(1,99) for _ in range(n)]
    else:
        raw=st.text_input("Comma-separated integers","8, 3, 7, 1, 9, 2")
        try:
            values=[int(x.strip()) for x in raw.split(",") if x.strip()]
            if not 2 <= len(values) <= 25: st.error("Enter between 2 and 25 integers."); st.stop()
        except ValueError: st.error("Use integers separated by commas."); st.stop()

steps=make_steps(values,algorithm)
meta=SORTS[algorithm]
st.subheader(algorithm)
st.write(meta["idea"])
a,b,c,d=st.columns(4)
a.metric("Input length",len(values)); b.metric("Recorded steps",len(steps)); c.metric("Time (average)",meta["average"]); d.metric("Extra space",meta["space"])
step_no=st.slider("Move through the simulation",0,len(steps)-1,0)
step=steps[step_no]
st.info(f"Step {step_no+1}/{len(steps)} — {step['message']}")
chart=pd.DataFrame({"Position":list(range(len(step["array"]))),"Value":step["array"],"State":["Active" if i in step["active"] else "Other" for i in range(len(step["array"]))]})
st.plotly_chart(px.bar(chart,x="Position",y="Value",color="State",text="Value",title="Array state at selected step"),use_container_width=True)
x,y=st.columns(2); x.metric("Comparisons so far",step["comparisons"]); y.metric("Writes / moves so far",step["writes"])
with st.expander("Algorithm complexity and learning notes"):
    st.markdown(f"- **Best case:** {meta['best']}\n- **Average case:** {meta['average']}\n- **Worst case:** {meta['worst']}\n- **Auxiliary space:** {meta['space']}\n- **How it works:** {meta['idea']}")
    st.warning("Recorded operations are a teaching trace for this implementation; timing and counts can vary between implementations.")
trace=pd.DataFrame([{"step":i+1,"message":s["message"],"array_state":str(s["array"]),"comparisons":s["comparisons"],"writes":s["writes"]} for i,s in enumerate(steps)])
st.download_button("Download full simulation trace (CSV)",trace.to_csv(index=False).encode(),"algorithm_trace.csv","text/csv")
st.subheader("Compare sorting algorithms on the same input")
comparison=[]
for name in SORTS:
    run=make_steps(values,name); last=run[-1]
    comparison.append({"Algorithm":name,"Best case":SORTS[name]["best"],"Average case":SORTS[name]["average"],"Worst case":SORTS[name]["worst"],"Comparisons":last["comparisons"],"Writes / moves":last["writes"],"Sorted correctly":last["array"]==sorted(values)})
st.dataframe(pd.DataFrame(comparison),use_container_width=True)
st.caption("Project track: Option 3 — simulation website clone. The interaction pattern is inspired by the instructor-listed Algo Lab reference, with original implementation and teaching features.")
