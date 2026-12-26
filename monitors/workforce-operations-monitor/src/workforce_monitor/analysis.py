from datetime import datetime
def minutes(value):h,m=map(int,value.split(":"));return h*60+m
def analyze(rows):
    output=[]
    for row in rows:
        scheduled=minutes(row["end_time"])-minutes(row["start_time"])
        worked=0 if not row["clock_in"] or not row["clock_out"] else minutes(row["clock_out"])-minutes(row["clock_in"])
        late=max(0,minutes(row["clock_in"])-minutes(row["start_time"])) if row["clock_in"] else 0
        item={**row,"scheduled_hours":round(scheduled/60,2),"worked_hours":round(worked/60,2),"overtime_hours":round(max(0,worked-scheduled)/60,2),"late_minutes":late}
        output.append(item)
    departments={}
    for x in output:
        d=departments.setdefault(x["department"],{"department":x["department"],"scheduled":0,"present":0,"absent":0})
        d["scheduled"]+=1
        if x["status"]=="absent":d["absent"]+=1
        elif x["status"] in {"present","late"}:d["present"]+=1
    return output,list(departments.values())
