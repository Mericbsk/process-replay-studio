from datetime import datetime, timedelta, timezone
from core import analyze
import web_common
def sample():
    lines=["case_id,activity,timestamp"]
    for i in range(12):
        t=datetime(2026,1,1,8,0,tzinfo=timezone.utc)+timedelta(days=i)
        for name,delay in [("Received",0),("Review",12+i%4*3),("Packed",45+i%5*12),("Delivered",25+i%3*5)]:
            t+=timedelta(minutes=delay)
            lines.append(f"ORD-{i+1:02d},{name},{t.isoformat()}")
    return "\n".join(lines)
web_common.EXAMPLE={"csv":sample()}
def run(data):
    return analyze(data.get("csv",""),data.get("activity",""),data.get("reduction",0))
web_common.run=run
if __name__=="__main__": web_common.serve()
