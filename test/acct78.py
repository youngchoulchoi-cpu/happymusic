src=open('/home/claude/test/human78.py').read();head,rest=src.split("    vis=lambda")
body='''    st={'ans':{'ok':True,'pass':'P1'}}
    for w,h in((390,760),(320,600),(1360,850)):
        c,g=await new(st);await g.set_viewport_size({'width':w,'height':h});await g.goto(U);await g.wait_for_selector('#m:not([hidden])');await g.fill('#id','siheom');await g.fill('#pw','abcd12345');await g.click('#go');await RDY(g);await g.wait_for_timeout(1000)
        for x in('#obStart','#obNickSkip','#obGo'):
            if await g.locator(x).count() and await g.is_visible(x):await g.click(x);await g.wait_for_timeout(700)
        await g.screenshot(path=f'/tmp/w/ac{w}.png');v=await g.is_visible('#awB');ok(f'{w}: account button visible',v)
        ok(f'{w}: no sideways overflow',await g.evaluate('()=>document.documentElement.scrollWidth<=innerWidth'))
        if v:
            await g.click('#awB');t=await g.inner_text('#aw');ok(f'{w}: logout and password there','로그아웃' in t and '비밀번호 바꾸기' in t,t);await g.screenshot(path=f'/tmp/w/am{w}.png')
            await g.click('#aw [data-a=pw]');ok(f'{w}: password form opens',await g.is_visible('#aw2'));await g.click('#aw form[data-v=pw] [data-a=back]');await g.click('#aw [data-a=out]');await g.wait_for_timeout(2500);ok(f'{w}: logout returns to login',await g.is_visible('#m') or await g.is_visible('#hum'))
        await c.close()
    await b.close()
  from PIL import Image
  o=Image.new('RGB',(1500,760));x=0
  for f in('ac390','am390','ac320'):
    i=Image.open(f'/tmp/w/{f}.png').convert('RGB');o.paste(i,(x,0));x+=i.width+10
  i=Image.open('/tmp/w/ac1360.png').convert('RGB').crop((0,0,1360,850)).resize((380,238));o.paste(i,(x,0));o.save('/tmp/w/m.png')
asyncio.run(main());print('fails',F)
'''
exec(compile(head+body,'t','exec'))
