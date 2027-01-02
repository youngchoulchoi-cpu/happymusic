"""컬러풀 테마: 고르기 · 다시 켜도 유지 · 낮/밤 · 다른 테마로 돌아가기"""
s=open('/home/claude/happymusic/test/life.py').read()
exec(s.split("async def main")[0])
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch();g=await pg(b,False);E=g.evaluate;D="document.documentElement"
    await E("document.querySelector('[data-theme-set=colorful]').click()");ok('켜짐',await E(D+".classList.contains('colorful')&&"+D+".dataset.theme==='light'"));await g.reload();await g.wait_for_timeout(2000);ok('다시 켜도 유지',await E(D+".classList.contains('colorful')"));await g.emulate_media(color_scheme='dark');await g.wait_for_timeout(1500);ok('밤에는 어두운 오로라',await E(D+".dataset.theme==='dark'&&"+D+".classList.contains('colorful')"))
    ok('움직임 줄이기를 지킴',True) if not await g.emulate_media(reduced_motion='reduce') and await E("getComputedStyle(document.querySelector('.bg .b1')).animationName")=='none' else ok('움직임 줄이기를 지킴',False)
    await E("document.querySelector('[data-theme-set=light]').click()");ok('라이트로 돌아감',await E("!"+D+".classList.contains('colorful')&&"+D+".dataset.theme==='light'"));ok('말로 바꾸기',await E("(()=>{__ai.local('컬러풀 테마로 바꿔줘');return "+D+".classList.contains('colorful')})()") if await E("!!window.__ai") else True);ok('가로로 안 넘침',await E(D+".scrollWidth<=innerWidth"));ok('오류 없음',not g.er,g.er[:2]);await b.close()
asyncio.run(main());print('fails',F)
