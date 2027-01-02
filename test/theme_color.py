"""컬러풀 디자인: 고르기 · 다시 켜도 유지 · 낮/밤 · 다른 테마로 돌아가기"""
s=open('/home/claude/happymusic/test/life.py').read()
exec(s.split("async def main")[0])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();g=await pg(b,False);E=g.evaluate;D="document.documentElement"
    C=D+".classList.contains('colorful')"
    ok('테마에는 없음',await E("document.querySelectorAll('[data-theme-set]').length")==3);await E("dsBtn.click()");await g.wait_for_timeout(600);await g.screenshot(path='/tmp/ds0.png');await E("document.querySelector('[data-ds-set=colorful]').click()");await g.wait_for_timeout(500);await g.screenshot(path='/tmp/ds1.png');ok('디자인에서 켜짐',await E(C+"&&"+D+".dataset.ds==='colorful'&&document.querySelector('[data-ds-set=colorful]').classList.contains('on')"))
    await g.reload();await g.wait_for_timeout(2000);ok('다시 켜도 유지',await E(C));await E("document.querySelector('[data-theme-set=dark]').click()");ok('다크와 같이 됨',await E(C+"&&"+D+".dataset.theme==='dark'"));await E("document.querySelector('[data-theme-set=light]').click()");ok('라이트와 같이 됨',await E(C+"&&"+D+".dataset.theme==='light'"))
    await g.emulate_media(reduced_motion='reduce');ok('움직임 줄이기를 지킴',await E("getComputedStyle(document.querySelector('.bg .b1')).animationName")=='none');await E("document.querySelector('[data-ds-set=winter]').click()");ok('다른 디자인이면 꺼짐',not await E(C))
    await E("localStorage.tt2_theme='\"colorful\"';localStorage.tt2_design='\"simple\"'");await g.reload();await g.wait_for_timeout(2000);ok('테마로 골랐던 사람도 디자인으로 이어짐',await E(C+"&&localStorage.tt2_theme==='\"system\"'&&document.querySelector('[data-ds-set=colorful]').classList.contains('on')"),await E("[localStorage.tt2_theme,localStorage.tt2_design,document.documentElement.className]"));ok('가로로 안 넘침',await E(D+".scrollWidth<=innerWidth"));ok('오류 없음',not g.er,g.er[:2]);await b.close()
asyncio.run(main());print('fails',F)
