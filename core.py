"""Event-log analysis and a simple outgoing-lag scenario model."""
import csv
import io
import math
from collections import defaultdict
from datetime import datetime
from statistics import median

def percentile(values, p):
    if not values: return None
    s=sorted(values);pos=(len(s)-1)*p;lo=math.floor(pos);hi=math.ceil(pos)
    return s[lo]+(s[hi]-s[lo])*(pos-lo)

def parse(text):
    if not isinstance(text,str) or not text.strip() or len(text)>80000:
        raise ValueError("Provide up to 80,000 characters of CSV.")
    reader=csv.DictReader(io.StringIO(text.strip()))
    if not {"case_id","activity","timestamp"}.issubset(reader.fieldnames or []):
        raise ValueError("Required columns are case_id, activity, timestamp.")
    cases=defaultdict(list);seen=set();count=0
    for line,row in enumerate(reader,2):
        try:
            case=row["case_id"].strip();activity=row["activity"].strip()
            stamp=datetime.fromisoformat(row["timestamp"].strip().replace("Z","+00:00"))
            if not case or not activity or stamp.tzinfo is None: raise ValueError()
            ts=stamp.timestamp();key=(case,activity,ts)
            if key in seen: raise ValueError()
        except (ValueError,TypeError,AttributeError,OverflowError):
            raise ValueError(f"Invalid or duplicate event at row {line}. Include a timezone.")
        seen.add(key);cases[case].append((ts,line,activity));count+=1
        if count>3000: raise ValueError("Maximum 3,000 events.")
    if not cases: raise ValueError("No events found.")
    if len({event[2] for events in cases.values() for event in events}) > 12:
        raise ValueError("Maximum 12 distinct activities for the process map.")
    return {k:sorted(v) for k,v in sorted(cases.items())}

def analyze(text, reduce_activity="", reduction=0):
    cases=parse(text)
    if type(reduction) not in (int,float) or not math.isfinite(reduction) or not 0<=reduction<=90:
        raise ValueError("Reduction must be 0–90 percent.")
    if not isinstance(reduce_activity,str): raise ValueError("Invalid activity.")
    transitions=defaultdict(list);traces=[];activity_positions=defaultdict(list)
    for case,events in cases.items():
        start=events[0][0];baseline=events[-1][0]-start;elapsed=0;trace=[]
        for i,(ts,_,activity) in enumerate(events):
            activity_positions[activity].append(i/max(len(events)-1,1))
            trace.append({"activity":activity,"baseline":round((ts-start)/60,3),"scenario":round(elapsed/60,3)})
            if i+1<len(events):
                next_ts,_,next_activity=events[i+1];lag=next_ts-ts
                transitions[(activity,next_activity)].append(lag/60)
                elapsed+=lag*(1-reduction/100 if activity==reduce_activity else 1)
        traces.append({"id":case,"baseline_minutes":round(baseline/60,3),"scenario_minutes":round(elapsed/60,3),"events":trace})
    edges=[{"source":a,"target":b,"count":len(v),"median":round(median(v),2),
            "p90":round(percentile(v,.9),2),"total":round(sum(v),2)} for (a,b),v in sorted(transitions.items())]
    edges.sort(key=lambda e:-e["total"])
    activities=sorted(activity_positions,key=lambda k:(sum(activity_positions[k])/len(activity_positions[k]),k))
    base=[t["baseline_minutes"] for t in traces];scenario=[t["scenario_minutes"] for t in traces]
    return {"cases":traces,"activities":activities,"edges":edges,"case_count":len(traces),
            "baseline_median":round(median(base),2),"scenario_median":round(median(scenario),2),
            "baseline_p90":round(percentile(base,.9),2),"scenario_p90":round(percentile(scenario,.9),2),
            "reduce_activity":reduce_activity,"reduction":reduction}
