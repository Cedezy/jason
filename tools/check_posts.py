import sys, traceback
sys.path.insert(0, r"c:\\sweet bunny cake\\Cakes_and_Dessert_blog")
from app import app

paths = ['/post/1', '/post/2', '/post/3']
with app.test_client() as c:
    for p in paths:
        try:
            r = c.get(p)
            print(p, 'status', r.status_code, 'len', len(r.data))
            preview = r.get_data(as_text=True)[:400]
            print(preview.replace('\n',' '))
        except Exception:
            traceback.print_exc()
