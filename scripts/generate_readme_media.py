"""Renderiza prévias estáticas das telas do ARAMind para o README (Pillow)."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
OUT=Path(__file__).resolve().parents[1]/'assets'/'previews'; OUT.mkdir(parents=True,exist_ok=True)
W,H=1440,960
PAPER='#F5F3EC'; CARD='#FFFEFA'; INK='#282D29'; MUTED='#747B73'; LINE='#E2E2D9'; LEAF='#526C5A'; DARK='#294237'; SOFT='#EEEBE2'; CLAY='#B7775D'
SANS='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'; BOLD='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; SERIF='/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
def f(sz,b=False,s=False): return ImageFont.truetype(SERIF if s else BOLD if b else SANS,sz)
def t(d,xy,s,sz=12,c=INK,b=False,serif=False): d.text(xy,s,font=f(sz,b,serif),fill=c)
def box(d,xy,r=10,fill=CARD,outline=None): d.rounded_rectangle(xy,r,fill=fill,outline=outline,width=1)
def base(active='Resumir material'):
 im=Image.new('RGB',(W,H),PAPER);d=ImageDraw.Draw(im);d.rectangle((0,0,270,H),fill='#EDEAE1');d.line((269,0,269,H),fill='#DEDED4')
 box(d,(28,26,68,66),12,DARK);t(d,(36,27),'a.',25,PAPER,serif=True);t(d,(82,27),'ARAMind',19,INK,True);t(d,(82,51),'ESTUDAR COM INTENÇÃO',8,MUTED,True);d.line((28,84,242,84),fill='#D9D8CE');t(d,(30,107),'SEU ESPAÇO',9,MUTED,True)
 nav=[('▤','Resumir material'),('↗','Conversar com o tutor'),('✳','Revisar e praticar'),('◷','Histórico local')]
 for i,(ic,label) in enumerate(nav):
  y=132+i*47
  if label==active: box(d,(24,y,245,y+38),8,'#DDE2D8')
  t(d,(39,y+10),ic,14,LEAF if label==active else MUTED,True);t(d,(67,y+12),label,11,DARK if label==active else '#5F675F',label==active)
 box(d,(25,763,245,891),10,'#E4E1D6','#D9D8CE');t(d,(42,782),'UM LUGAR PARA PENSAR',8,LEAF,True);t(d,(42,805),'Seus textos ficam seus.',12,INK,True);t(d,(42,829),'Leia, pergunte e volte às',10,MUTED);t(d,(42,846),'ideias quando precisar.',10,MUTED);t(d,(29,920),'ARAMIND · ESTUDOS COM CALMA',8,MUTED,True)
 t(d,(305,33),'ESTUDO / '+active.upper(),9,LEAF,True);box(d,(1263,20,1389,53),16,CARD,LINE);d.ellipse((1276,29,1286,39),fill='#7A987F');t(d,(1294,30),'API configurável',8,'#556354',True)
 return im,d
def heading(d,title,copy):t(d,(305,68),title,38,INK,serif=True);t(d,(307,122),copy,12,MUTED)
def summary():
 im,d=base();heading(d,'Deixe as ideias respirarem.','Um texto por vez. O ARAMind ajuda a separar o essencial sem apagar as nuances.')
 box(d,(305,174,970,525),13,CARD,LINE);t(d,(330,198),'MATERIAL DE ESTUDO',9,LEAF,True);box(d,(787,190,942,218),14,'#F0EFE8','#E4E3DA');t(d,(803,198),'Aula 04 · Biologia',8,'#687168',True);d.line((330,235,945,235),fill=LINE)
 lines=['A fotossíntese é o processo pelo qual plantas, algas e algumas bactérias','convertem energia luminosa em energia química. Nas plantas, ocorre nos','cloroplastos: a clorofila capta luz, que impulsiona reações entre água e','dióxido de carbono. Como produtos, formam-se glicose e oxigênio.','','A etapa dependente de luz acontece nas membranas dos tilacoides. Nela,','a água é quebrada e libera oxigênio; ATP e NADPH armazenam energia para','a etapa seguinte. No ciclo de Calvin, no estroma, o carbono do CO₂ é','incorporado em moléculas orgânicas usando essa energia.','','A etapa luminosa para sem luz; a respiração da planta, por outro lado, continua.']
 y=254
 for line in lines:
  if line:t(d,(331,y),line,12,'#555D56')
  y+=20
 t(d,(330,486),'184 palavras · leitura de 1 min',9,MUTED)
 box(d,(990,174,1390,525),13,'#F0EEE5','#E2E0D7');t(d,(1015,198),'PREPARAR SÍNTESE',9,LEAF,True);t(d,(1015,232),'Tamanho',10,'#545D55',True)
 for i,(label,on) in enumerate([('Enxuto',False),('Equilibrado',True),('Detalhado',False)]):
  x=1015+i*114;box(d,(x,254,x+106,285),7,DARK if on else CARD,None if on else LINE);t(d,(x+13,264),label,8,PAPER if on else '#616A61',on)
 t(d,(1015,308),'Nível de linguagem',10,'#545D55',True);box(d,(1015,330,1364,367),7,CARD,LINE);t(d,(1030,342),'Direto e acessível',9,'#5C655D');t(d,(1338,341),'⌄',11,MUTED)
 t(d,(1015,385),'Foco extra',10,'#545D55',True);box(d,(1015,407,1364,444),7,CARD,LINE);t(d,(1030,419),'Conceitos e etapas',9,'#5C655D');box(d,(1015,496,1364,526),7,DARK);t(d,(1120,505),'Organizar ideias  →',9,PAPER,True)
 box(d,(305,545,1390,925),13,CARD,LINE);t(d,(330,569),'SÍNTESE DO MATERIAL',9,LEAF,True);t(d,(330,593),'Fotossíntese, sem complicar',23,DARK,serif=True);t(d,(330,631),'Plantas convertem luz em energia química e usam essa energia para',12,'#535B54');t(d,(330,651),'incorporar carbono em moléculas orgânicas.',12,'#535B54')
 box(d,(330,693,1365,759),8,'#F1F0E9');t(d,(349,710),'A IDEIA CENTRAL',8,LEAF,True);t(d,(349,730),'A luz inicia o fluxo de energia; o carbono do CO₂ entra na glicose.',11,INK,True)
 for i,line in enumerate(['Tilacoides: reações com luz quebram água e formam ATP e NADPH.','Ciclo de Calvin: no estroma, o CO₂ é incorporado usando essa energia.','A etapa luminosa para sem luz; a respiração da planta continua.']):
  yy=783+i*35;d.ellipse((333,yy+3,341,yy+11),fill=CLAY if i==2 else LEAF);t(d,(355,yy),line,11,'#4E5850')
 return im
def assistant():
 im,d=base('Conversar com o tutor');heading(d,'Pergunte até fazer sentido.','Um tutor que acompanha o fio da conversa e volta ao material quando a resposta está por lá.')
 box(d,(305,178,1390,237),11,'#E9E9DF','#DEDED4');t(d,(329,195),'MATERIAL ATIVO',8,LEAF,True);t(d,(329,213),'Aula 04 · Biologia  /  184 palavras',10,'#4D584F',True)
 box(d,(575,274,1376,357),12,'#E8E8DE');t(d,(599,293),'Não entendi o que acontece no ciclo de Calvin. Ele usa luz diretamente?',11,'#3F4941');t(d,(599,319),'Pode explicar comparando com a etapa anterior?',11,'#3F4941')
 box(d,(324,383,1129,550),12,CARD,LINE);box(d,(342,399,368,425),8,DARK);t(d,(348,402),'a.',13,PAPER,serif=True);t(d,(382,402),'ARAMIND',8,LEAF,True)
 for i,line in enumerate(['Pense nas duas etapas como uma pequena cozinha. Primeiro,','a fase luminosa prepara a energia — ATP e NADPH — nos tilacoides.','Depois, o ciclo de Calvin usa essa energia no estroma para','montar moléculas com o carbono do CO₂. Ele não captura luz','diretamente; depende do que a etapa anterior produziu.']):t(d,(349,444+i*20),line,11,'#4B554D')
 box(d,(324,576,1129,658),12,CARD,LINE);t(d,(349,594),'Então o ciclo de Calvin poderia funcionar à noite?',11,'#3F4941')
 box(d,(1151,274,1390,496),12,'#F0EEE5','#E2E0D7');t(d,(1171,294),'JEITO DE ESTUDAR',8,LEAF,True);t(d,(1171,321),'Peça para o tutor',11,INK,True)
 for i,line in enumerate(['dar um exemplo','explicar um termo','comparar duas ideias','fazer uma pergunta']):d.ellipse((1174,352+i*29,1182,360+i*29),fill=CLAY if i==3 else LEAF);t(d,(1191,349+i*29),line,9,'#59635A')
 box(d,(324,685,1376,812),12,CARD,LINE);t(d,(350,704),'SUA PERGUNTA',8,MUTED,True);t(d,(350,733),'Escreva uma dúvida, peça um exemplo ou conte o que já entendeu…',11,'#9A9E96');d.line((350,761,1347,761),fill=LINE);t(d,(350,781),'✓  Envio para a API permitido nesta sessão',9,'#788078');box(d,(1284,773,1349,804),7,DARK);t(d,(1306,780),'↑',15,PAPER,True)
 return im
def review():
 im,d=base('Revisar e praticar');heading(d,'Aprender também é lembrar.','Tente recuperar a ideia antes de abrir a resposta. A revisão começa nesse pequeno esforço.')
 box(d,(305,174,1390,226),10,'#E9E9DF','#DEDED4');t(d,(328,190),'MATERIAL ATIVO',8,LEAF,True);t(d,(328,207),'Aula 04 · Biologia  /  Fotossíntese',10,'#4D584F',True)
 box(d,(305,246,1390,293),8,CARD,LINE);box(d,(318,254,497,286),6,DARK);t(d,(348,264),'Cartões de revisão',9,PAPER,True);t(d,(534,264),'Questionário',9,MUTED);t(d,(1152,264),'6 cartões preparados',9,LEAF,True)
 box(d,(305,316,1023,865),13,CARD,LINE);t(d,(331,341),'CARTÃO 02 · PERGUNTA',8,LEAF,True);t(d,(331,395),'Qual é a função do ATP e do',26,DARK,serif=True);t(d,(331,430),'NADPH na fotossíntese?',26,DARK,serif=True);d.line((331,492,997,492),fill=LINE);t(d,(331,518),'Antes de revelar, tente explicar com suas palavras.',11,MUTED);box(d,(331,568,524,609),8,DARK);t(d,(355,581),'Revelar resposta',10,PAPER,True);t(d,(331,738),'SEU RITMO',8,LEAF,True);t(d,(331,764),'2 de 6 cartões vistos',11,'#535C54')
 for i in range(6):box(d,(491+i*36,757,517+i*36,765),4,DARK if i<2 else LINE)
 box(d,(1044,316,1390,865),13,'#F0EEE5','#E2E0D7');t(d,(1068,342),'ESTE CONJUNTO',8,LEAF,True);t(d,(1068,369),'Fotossíntese',20,DARK,serif=True);t(d,(1068,403),'Aula 04 · 6 cartões',9,MUTED);d.line((1068,432,1364,432),fill='#DCDAD0')
 for i,(title,status) in enumerate([('Pigmento que capta luz','VISTO'),('ATP e NADPH','AGORA'),('Ciclo de Calvin','PRÓXIMO'),('Fatores de velocidade','PRÓXIMO')]):
  yy=459+i*66;t(d,(1068,yy),f'0{i+1}',8,CLAY if i==1 else MUTED,True);t(d,(1096,yy),title,9,INK,True);t(d,(1096,yy+19),status,7,LEAF if i==1 else MUTED,True);d.line((1068,yy+46,1364,yy+46),fill='#DCDAD0')
 box(d,(1068,750,1364,803),8,CARD,'#DCDAD0');t(d,(1091,769),'Gerar questionário  →',9,'#59645B',True)
 return im
screens=[summary(),assistant(),review()]
for n,img in zip(['resumo.png','assistente.png','revisao.png'],screens):img.save(OUT/n,optimize=True)
frames=[im.convert('P',palette=Image.Palette.ADAPTIVE,colors=128) for im in screens]
frames[0].save(OUT/'aramind-tour.gif',save_all=True,append_images=frames[1:],duration=[1400,1400,1500],loop=0,optimize=True,disposal=2)
print('Prévias do README criadas:',*[p.name for p in OUT.iterdir()])