import sys,build,content
content.KEYS
build.app(content.KEYS,['/home/claude/choba/index.html','/home/claude/athome-kakeibo/index.html'])
if len(sys.argv)>1: build.pdf('out/AtHome家計簿 マニュアル.pdf',sys.argv[1])
