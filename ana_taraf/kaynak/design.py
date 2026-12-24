"""Ana taraf karti: tek dogruluk kaynagi. Sema, PCB, BOM ve CPL bu tablodan uretilir."""
G='GND'; V12='+12V'; V5='+5V'; V3='+3V3'; V6='+6V'
C={}
def add(ref,sym,fp,val,pins,pos,sheet,mpn='',lcsc='',mount='SMD'):
    C[ref]=dict(sym=sym,fp=fp,val=val,pins={str(k):v for k,v in pins.items()},pos=pos if len(pos)==4 else (*pos,'F'),sheet=sheet,mpn=mpn,lcsc=lcsc,mount=mount)
RL={'10k':'C25804','1k':'C21190','2.2k':'C4190','100k':'C25803'}
def R(ref,val,a,b,pos,sheet): add(ref,'Device:R','R_0603_1608Metric',val,{1:a,2:b},pos,sheet,f'0603 %1 {val}',RL.get(val,''))
def Cc(ref,val,a,b,pos,sheet,fp='C_0603_1608Metric',mpn=''): add(ref,'Device:C',fp,val,{1:a,2:b},pos,sheet,mpn or f'0603 X7R 50V {val}','C14663' if val=='100nF' else 'C45783' if val=='22uF' else '')
def XH(ref,n,val,pins,pos,sheet): add(ref,f'Connector_Generic:Conn_01x0{n}',f'JST_XH_B{n}B-XH-A_1x0{n}_P2.50mm_Vertical',val,pins,pos,sheet,f'JST B{n}B-XH-A',{3:'C144394',4:'C144395'}.get(n,''),'THT')
TB='TerminalBlock_Phoenix_MKDS-1,5-2-5.08_1x02_P5.08mm_Horizontal'
# ================= GIRIS + MOTOR HATTI =================
s='giris'
add('J1','Connector_Generic:Conn_01x02',TB,'12V GIRIS',{1:'V12_IN',2:G},(5.6,11.5,270),s,'Phoenix MKDS 1,5/2-5,08 (veya 5.08 mm 2li klemens)','','THT')
add('F1','Device:Fuse','Fuseholder_Blade_Mini_Keystone_3568','10A',{1:'V12_IN',2:'V12_F'},(15.5,9.5,0),s,'Keystone 3568 + mini bicak sigorta 10A','','THT')
add('Q1','Device:Q_PMOS_GDS','TO-252-2','AOD4185',{1:'PG',2:'V12_F',3:V12},(36,11.2,180),s,'AOS AOD4185 (P, -40V, TO-252)')
add('D2','Device:D_Zener','D_SOD-123','BZT52C15',{1:V12,2:'PG'},(44.9,11.2,270),s,'BZT52C15 SOD-123')
R('R1','10k','PG',G,(44.5,15.5,0),s)
add('C1','Device:C_Polarized','CP_Radial_D10.0mm_P5.00mm','1000uF 25V',{1:V12,2:G},(50,10.5,0),s,'Low-ESR 1000uF 25V D10 P5','','THT')
add('D1','Device:D_Zener','D_SMB','SMBJ15A',{1:V12,2:G},(50.5,18.4,0),s,'SMBJ15A tek yonlu')
add('J2','Connector_Generic:Conn_01x02',TB,'ACIL STOP (NC)',{1:'V12_ES',2:V12},(63.5,74.6,0),s,'Phoenix MKDS 1,5/2-5,08 (veya 5.08 mm 2li klemens)','','THT')
add('F2','Device:Fuse','Fuseholder_Blade_Mini_Keystone_3568','3A',{1:'V12_ES',2:'V12_M'},(58.8,62.0,0),s,'Keystone 3568 + mini bicak sigorta 3A','','THT')
add('C2','Device:C_Polarized','CP_Radial_D10.0mm_P5.00mm','470uF 25V',{1:'V12_M',2:G},(77.3,61.0,270),s,'Low-ESR 470uF 25V D10 P5','','THT')
add('D3','Device:D_Zener','D_SMB','SMBJ15A',{1:'V12_M',2:G},(75.3,74.0,270),s,'SMBJ15A tek yonlu')
def led(ref,r,rv,src,mid,val,x,y,sh,rx=3.1):
    add(ref,'Device:LED','LED_0603_1608Metric',val,{1:G,2:mid},(x,y,0),sh,'0603 LED'); R(r,rv,src,mid,(x+rx,y,180),sh)
led('DL1','R25','4.7k',V12,'DL1_A','YESIL (12V)',36.6,17.3,s)
led('DL2','R26','4.7k','V12_M','DL2_A','YESIL (MOTOR)',68.6,57.6,s)
# ================= 5V 5A (TPS5450) =================
s='guc'
add('U1','yk:TPS5450DDA','TI_SO-PowerPAD-8_ThermalVias','TPS5450DDA',{1:'BOOT5',4:'FB5',6:G,7:V12,8:'SW5',9:G},(36,30.5,270),s,'TI TPS5450DDAR')
Cc('C3','10uF',V12,G,(35.4,36.2,180),s,'C_1206_3216Metric','1206 X7R 25V 10uF')
Cc('C4','10uF',V12,G,(35.4,38.8,180),s,'C_1206_3216Metric','1206 X7R 25V 10uF')
Cc('C5','10nF','BOOT5','SW5',(41.4,27.72,0),s)
add('D4','Device:D_Schottky','D_SMC','SS54',{1:'SW5',2:G},(42,39.6,270),s,'SS54 / B540C (40V 5A, SMC)')
add('L1','Device:L','L_Sunlord_MWSA1206S-150','15uH',{1:'SW5',2:V5},(52,27.9,0),s,'Sunlord MWSA1206S-150MT')
R('R2','10k',V5,'FB5',(35.7,24.9,180),s); R('R3','3.16k','FB5',G,(32.5,24.9,180),s)
add('C6','Device:C_Polarized','CP_Elec_8x6.7','330uF 10V',{1:V5,2:G},(64.2,30.4,270),s,'Polimer 330uF 10V, ESR 15-35 mohm')
add('J4','Connector_Generic:Conn_01x02','JST_VH_B2P-VH_1x02_P3.96mm_Vertical','Pi 4 5V',{1:V5,2:G},(61,9,0),s,'JST B2P-VH','','THT')
Cc('C7','100nF',V5,G,(64.7,16.2,0),s)
led('DL3','R27','2.2k',V5,'DL3_A','YESIL (5V)',52.5,37.2,s)
# ================= 6V 2A (TPS54202) =================
add('U2','Regulator_Switching:TPS54202DDC','SOT-23-6','TPS54202DDC',{1:G,2:'SW6',3:V12,4:'FB6',6:'BST6'},(24,50,0),s,'TPS54202DDCR','C191884')
Cc('C8','10uF',V12,G,(22.4,54.5,0),s,'C_1206_3216Metric','1206 X7R 25V 10uF')
Cc('C9','100nF',V12,G,(23.65,52.5,0),s)
Cc('C10','100nF','BST6','SW6',(24.3,47.4,180),s)
add('L2','Device:L','L_Sunlord_SWPA6045S','15uH',{1:V6,2:'SW6'},(18.2,49.6,0),s,'Sunlord SWPA6045S150MT')
R('R4','100k',V6,'FB6',(28.3,51.0,180),s); R('R5','11k','FB6',G,(28.3,49.4,0),s)
Cc('C11','75pF',V6,'FB6',(28.3,52.6,180),s,mpn='0603 C0G 50V 75pF')
Cc('C12','22uF',V6,G,(12.6,46.8,90),s,'C_0805_2012Metric','0805 X5R 10V 22uF')
Cc('C13','22uF',V6,G,(12.6,51.6,270),s,'C_0805_2012Metric','0805 X5R 10V 22uF')
led('DL4','R28','2.2k',V6,'DL4_A','YESIL (6V)',3.4,44.0,s)
# ================= KOPRU =================
s='kopru'
esp={1:G,2:G,3:V3,4:'BOOT',7:'VAC',8:'VBUS_ADC',14:'LED1',15:'PUMP',16:'LED2',17:'VALVE',18:'LED_T',19:'LED_B',20:'ESTOP',23:'USB_DN',24:'USB_DP',27:'CAN_RX',30:'CAN_TX',45:'EN',42:G,43:G}
esp.update({p:G for p in range(46,66)})
add('U3','yk:ESP32-S3-MINI-1','ESP32-S3-MINI-1','ESP32-S3-MINI-1-N8',esp,(80,12.8,0),s,'ESP32-S3-MINI-1-N8','C2913206')
R('R7','10k','BOOT',V3,(69.75,5.6,0),s); add('SW1','Switch:SW_Push','SW_SPST_B3U-1000P','BOOT',{1:'BOOT',2:G},(66.6,2.6,0),s,'Omron B3U-1000P','C231329')
Cc('C14','10uF',V3,G,(69.75,7.1,180),s,mpn='0603 X5R 10V 10uF'); Cc('C15','100nF',V3,G,(69.75,8.6,180),s)
R('R6','10k','EN',V3,(90.25,6.0,0),s); Cc('C16','1uF','EN',G,(90.25,7.6,0),s,mpn='0603 X7R 16V 1uF')
add('SW2','Switch:SW_Push','SW_SPST_B3U-1000P','RESET',{1:'EN',2:G},(96.6,11.4,270),s,'Omron B3U-1000P','C231329')
Cc('C22','100nF','VAC',G,(69.75,10.4,180),s); R('R15','10k','VAC_OUT','VAC',(69.75,11.9,0),s); R('R16','20k','VAC',G,(69.75,13.4,180),s)
R('R11','47k',V12,'VBUS_ADC',(69.75,14.9,0),s); R('R12','4.7k','VBUS_ADC',G,(69.75,16.4,180),s); Cc('C20','100nF','VBUS_ADC',G,(69.75,17.9,180),s)
add('D9','Diode:BAT54S','SOT-23','BAT54S',{1:G,2:V3,3:'VAC'},(69.9,20.9,0),s,'BAT54S SOT-23')
led('DL6','R30','1k','LED1','DL6_A','SARI (LED1)',72.2,24.6,s); led('DL7','R31','1k','LED2','DL7_A','MAVI (LED2)',72.2,26.2,s); led('DL5','R29','1k',V3,'DL5_A','KIRMIZI (3V3)',72.2,27.8,s)
R('R13','47k','V12_M','ESTOP',(75.3,30.2,0),s); R('R14','15k','ESTOP',G,(75.3,31.8,180),s); Cc('C21','100nF','ESTOP',G,(75.3,33.4,180),s)
add('J5','Connector_Generic:Conn_01x04','USB_C_Modul_4P_12x15mm','USB-C MODUL',{1:'VUSB',2:'USB_DN',3:'USB_DP',4:G},(86.05,38,90),s,'USB Type-C 4 pin baglanti karti 12x15 mm (V D- D+ G) + 4 pin 2.54 mm header','','THT')
add('D7','Power_Protection:USBLC6-2SC6','SOT-23-6','USBLC6-2SC6',{1:'USB_DP',2:G,3:'USB_DN',4:'USB_DN',5:'VUSB',6:'USB_DP'},(80.9,28.6,270),s,'USBLC6-2SC6','C7519')
add('D6','Device:D_Schottky','D_SOD-123','B5819W',{1:'V5L',2:'VUSB'},(80.4,38.0,0),s,'B5819W SOD-123','C8598')
add('D5','Device:D_Schottky','D_SOD-123','B5819W',{1:'V5L',2:V5},(80.4,41.0,0),s,'B5819W SOD-123','C8598')
add('U4','Regulator_Linear:AP2112K-3.3','SOT-23-5','AP2112K-3.3',{1:'V5L',2:G,3:'V5L',5:V3},(74.4,38.8,180),s,'AP2112K-3.3TRG1','C51118')
Cc('C17','10uF','V5L',G,(75.0,41.6,180),s,mpn='0603 X5R 10V 10uF'); Cc('C18','10uF',V3,G,(71.2,38.6,90),s,mpn='0603 X5R 10V 10uF')
add('M1','yk:TJA1050_MODUL','TJA1050_Modul_22x11.5mm','TJA1050 CAN MODULU',{1:V5,2:'CAN_TX',3:'CAN_RXD5',4:G,5:'CANH',6:'CANL'},(93.12,46,0),s,'LC Teknoloji TJA1050 CAN modulu 22x11.5 mm + 4 pin ve 2 pin 2.54 mm header','','THT')
R('R8','2.2k','CAN_TX',V3,(91.2,22.6,0),s); R('R9','2.2k','CAN_RXD5','CAN_RX',(91.2,24.2,180),s); R('R10','3.9k','CAN_RX',G,(91.2,25.8,0),s)
Cc('C19','10uF',V5,G,(97.4,47.2,270),s,mpn='0603 X5R 10V 10uF')
add('D8','Power_Protection:NUP2105L','SOT-23','NUP2105L',{1:'CANH',2:'CANL',3:G},(88.7,69.0,270),s,'NUP2105LT1G')
XH('J3',4,'YARDIMCI KARTLAR (CAN+12V)',{1:'CANH',2:'CANL',3:'V12_M',4:G},(89.2,75,180),s)
# ================= CIKISLAR + SENSOR =================
s='cikis'
XH('J6',3,'BASINC XGZP6847A',{1:V5,2:G,3:'VAC_OUT'},(50,75,0),s); Cc('C23','10uF',V5,G,(51.2,70.6,0),s,mpn='0603 X5R 10V 10uF')
add('D10','Device:D','D_SMA','S2M',{1:'V6_D',2:V6},(8.1,58.5,180),s,'S2M SMA (2A)')
add('JP1','Connector_Generic:Conn_01x03','PinHeader_1x03_P2.54mm_Vertical','POMPA: 6V / 12V',{1:'V6_D',2:'V_POMPA',3:V12},(14.2,58.5,90),s,'2.54mm 1x3 header + jumper','','THT')
def ch(k,x,yq,net,gate,src,dn,rg,rp,j,val,q,d=None,dv='',jx=0):
    add(q,'Transistor_FET:AO3400A','SOT-23','AO3400A',{1:gate,2:G,3:dn},(x,yq,270),'cikis','AO3400A','C20917')
    R(rg,'100',net,gate,(x+3.4,yq-1.0,180),'cikis'); R(rp,'10k',gate,G,(x+3.4,yq+.6,0),'cikis')
    if d: add(d,'Device:D_Schottky','D_SMA',dv,{1:src,2:dn},(x-2,69.9,0),'cikis',dv+' SMA')
    XH(j,2,val,{1:src,2:dn},(jx,75,0),'cikis')
ch(1,15.6,65,'PUMP','PUMP_G','V_POMPA','PUMP_N','R17','R18','J7','POMPA','Q2','D11','SS34',13.2)
ch(2,24.6,65,'VALVE','VALVE_G',V6,'VALVE_N','R19','R20','J8','VALF 6V','Q3','D12','SS14',22.2)
add('JP2','Connector_Generic:Conn_01x03','PinHeader_1x03_P2.54mm_Vertical','LED: 5V / 12V',{1:V5,2:'V_LED',3:V12},(34.5,62.5,90),s,'2.54mm 1x3 header + jumper','','THT')
ch(3,33.7,69,'LED_T','LED_T_G','V_LED','LEDT_N','R21','R22','J9','LED UST','Q4',jx=31.2)
ch(4,42.7,69,'LED_B','LED_B_G','V_LED','LEDB_N','R23','R24','J10','LED ALT','Q5',jx=40.2)
HOLES=[(4.5,4.5),(95.5,4.5),(4.5,75.5),(95.5,75.5)]
W,H=100.0,80.0
ANTX=(71.6,88.4)
# ust katman guc dolgulari (45 derece kenarli): (net, noktalar)
POUR=[
 ('V12_IN',[(4,9),(13.6,9),(14.6,8),(17,8),(17,14.4),(14.6,14.4),(13.2,13),(4,13)]),
 ('V12_F',[(24,8),(37.8,8),(37.8,14.2),(24,14.2)]),
 (V12,[(39.8,7.6),(51.3,7.6),(51.3,12.6),(49.7,14.2),(49.7,19.7),(47,19.7),(47,12.2),(45.3,10.5),(39.8,10.5)]),
 ('SW5',[(37.4,32.1),(41.2,32.1),(41.6,31.7),(41.6,27.1),(42,26.7),(44.1,26.7),(45.2,25.6),(48,25.6),(48,31.7),(43.9,35.8),(43.9,37.8),(40.6,37.8),(40.6,34.8),(40,34.2),(37.4,34.2)]),
 (V5,[(56,24.7),(59.4,21.3),(59.4,7.6),(62.6,7.6),(62.6,21.8),(65.4,24.6),(65.4,30.4),(56,30.4)]),
 (V6,[(4.8,46.9),(16.8,46.9),(16.8,51.5),(12,51.5),(9.6,53.9),(9.6,57.2),(7.2,59.6),(4.8,59.6)]),
 ('V12_ES',[(57.3,60.5),(60.3,60.5),(60.3,68.6),(65,73.3),(65,76),(62,76),(62,73.9),(57.3,69.2)]),
 ('V12_M',[(67.2,60.2),(78.6,60.2),(78.6,62.2),(75.4,65.4),(75.4,68.6),(76.2,69.4),(82.8,69.4),(85.7,72.3),(85.7,76.2),(83.3,76.2),(83.3,73.9),(82.6,73.2),(73.2,73.2),(67.2,67.2)]),
]
# ic guc katmani (In2)
Z3=[(67.6,6.4),(99.2,6.4),(99.2,43.0),(67.6,43.0)]
Z12=[(1.8,0.8),(65.8,0.8),(67.0,2.0),(67.0,43.6),(99.2,43.6),(99.2,78.2),(98.2,79.2),(1.8,79.2),(0.8,78.2),(0.8,1.8)]
