import sys, os
sys.path.insert(0,os.path.abspath(os.path.join(os.path.dirname(__file__),'../src')))
from telemetry import TelemetryIngestor
from concurrent.futures import ThreadPoolExecutor

def p(i,device='d1',ts='2026-01-01T00:00:00+00:00',value=1):return {'event_id':str(i),'device_id':device,'timestamp':ts,'value':value}
def test_valid_and_metrics():
 x=TelemetryIngestor();assert x.ingest(p(1))=='accepted';assert x.metrics()['accepted']==1

def test_duplicate_suppressed():
 x=TelemetryIngestor();assert x.ingest(p(1))=='accepted';assert x.ingest(p(1))=='rejected';assert x.metrics()['duplicates']==1

def test_out_of_order_rejected():
 x=TelemetryIngestor();assert x.ingest(p(1,ts='2026-01-02T00:00:00+00:00'))=='accepted';assert x.ingest(p(2,ts='2026-01-01T00:00:00+00:00'))=='rejected';assert x.metrics()['out_of_order']==1

def test_missing_and_bad_payloads():
 x=TelemetryIngestor();assert x.ingest({})=='rejected';assert x.ingest(p(2,value=float('nan')))=='rejected';assert x.ingest(p(3,ts='2026-01-01T00:00:00'))=='rejected';assert x.metrics()['rejected']==3

def test_parallel_unique_events():
 x=TelemetryIngestor()
 payloads=[p(i,device=f'd{i}',ts='2026-01-01T00:00:00+00:00') for i in range(1000)]
 with ThreadPoolExecutor(max_workers=16) as pool: results=list(pool.map(x.ingest,payloads))
 assert results.count('accepted')==1000;assert x.metrics()['accepted']==1000

def test_parallel_duplicate_race():
 x=TelemetryIngestor();payload=p('same')
 with ThreadPoolExecutor(max_workers=20) as pool: results=list(pool.map(lambda _:x.ingest(payload),range(50)))
 assert results.count('accepted')==1;assert results.count('rejected')==49;assert x.metrics()['duplicates']==49


def test_50000_event_ingestion_workload():
    x=TelemetryIngestor()
    payloads=[p(i,device=f'd{i}',ts='2026-01-01T00:00:00+00:00',value=i%100) for i in range(50000)]
    with ThreadPoolExecutor(max_workers=32) as pool: results=list(pool.map(x.ingest,payloads))
    assert results.count('accepted')==50000
    assert x.metrics()=={'accepted':50000,'rejected':0,'devices':50000,'duplicates':0,'out_of_order':0}
