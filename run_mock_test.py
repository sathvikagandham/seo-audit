import httpx
from app.crawler import crawl_site
from app.metrics import evaluate_metrics
from app.scoring import compute_overall_score
import app.crawler

# 1. Bypass the DNS check for the mock test
app.crawler.socket.getaddrinfo = lambda *args, **kwargs: [(2, 1, 6, '', ('93.184.216.34', 0))]

# 2. Create a fake website handler
def mock_handler(request):
    if request.url.path == "/":
        return httpx.Response(200, html="""<html><head><title>This is a perfect title that is 30-60 chars</title>
        <meta name='description' content='This is a meta description that is between 70 and 160 characters long. It is a good description.'>
        <script type='application/ld+json'>{"@context":"https://schema.org","@type":"WebSite"}</script></head>
        <body><h1>This is a valid H1 heading</h1><a href='/about'>About</a></body></html>""", headers={"content-type": "text/html"})
    elif request.url.path == "/about":
        return httpx.Response(200, html="""<html><head><title>Another valid title that is 30-60 chars long</title>
        <meta name='description' content='This is another meta description that is between 70 and 160 characters long. It is good.'></head>
        <body><h1>Another valid H1 here</h1></body></html>""", headers={"content-type": "text/html"})
    elif request.url.path == "/robots.txt":
        return httpx.Response(200, text="User-agent: *\nAllow: /", headers={"content-type": "text/plain"})
    elif request.url.path == "/llms.txt":
        return httpx.Response(200, text="Some llms txt", headers={"content-type": "text/plain"})
    return httpx.Response(404)

# 3. Inject the mock client into the crawler
transport = httpx.MockTransport(mock_handler)
client = httpx.Client(transport=transport)

print("Running audit on MOCK website...")
r = crawl_site('https://example.com', client=client)
m = evaluate_metrics(r)
score = compute_overall_score(m)

print(f"\nOverall SEO Score: {score}/100\n")
for x in m:
    print(f"[{x.name}] Score: {x.score} | Passed: {x.passed}")
    print(f"   Summary: {x.summary}")