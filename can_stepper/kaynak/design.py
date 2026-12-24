"""Yardimci kart: tek dogruluk kaynagi. Sema, PCB, BOM ve CPL bu tablodan uretilir."""
# ref: (sembol, footprint, deger, {pin:net}, (x,y,aci,yuz), {alanlar}, sayfa)
G='GND'; V12='+12V'; V5='+5V'; V3='+3V3'
C={}
def add(ref,sym,fp,val,pins,pos,sheet,mpn='',lcsc='',mount='SMD'):
    C[ref]=dict(sym=sym,fp=fp,val=val,pins={str(k):v for k,v in pins.items()},pos=pos,sheet=sheet,mpn=mpn,lcsc=lcsc,mount=mount)
def R(ref,val,a,b,pos,sheet,lcsc='',fp='R_0603_1608Metric',mpn=''): add(ref,'Device:R',fp,val,{1:a,2:b},pos,sheet,mpn or f'0603 %1 {val}',lcsc)
def Cc(ref,val,a,b,pos,sheet,lcsc='',fp='C_0603_1608Metric',mpn=''): add(ref,'Device:C',fp,val,{1:a,2:b},pos,sheet,mpn or f'0603 X7R {val}',lcsc)

# ---------------- MCU ----------------
esp={1:G,2:G,3:V3,4:'BOOT',8:'VBUS_ADC',9:'STEP',10:'DIR',11:'NTC',12:'SDA',13:'SCL',14:'LED1',15:'INDEX',16:'LED2',17:'AUX2',18:'AUX1',
     20:'DIAG',21:'TMC_TX',22:'PDN_UART',23:'USB_DN',24:'USB_DP',25:'TMC_EN',27:'CAN_RX',30:'CAN_TX',31:'SW1',32:'SW2',33:'CAN_S',45:'EN',42:G,43:G}
esp.update({p:G for p in range(46,66)})
add('U1','yk:ESP32-S3-MINI-1','ESP32-S3-MINI-1','ESP32-S3-MINI-1-N8',esp,(25,12.8,0,'F'),'mcu','ESP32-S3-MINI-1-N8','C2913206')
Cc('C17','10uF',V3,G,(14.75,6.95,180,'F'),'mcu',mpn='0603 X5R 10V 10uF')
Cc('C18','100nF',V3,G,(14.75,8.55,180,'F'),'mcu','C14663',mpn='0603 X7R 50V 100nF')
Cc('C19','1uF','EN',G,(35.25,7.6,0,'F'),'mcu',mpn='0603 X7R 16V 1uF')
R('R16','10k','EN',V3,(35.25,6.0,0,'F'),'mcu','C25804')
R('R19','10k','BOOT',V3,(14.75,5.35,0,'F'),'mcu','C25804')
R('R17','10k','SW1',V3,(39.0,20.85,180,'F'),'mcu','C25804')
R('R18','10k','SW2',V3,(35.6,20.85,0,'F'),'mcu','C25804')
add('SW1','Switch:SW_Push','SW_SPST_B3U-1000P','ID',{1:'SW1',2:G},(44.8,14.4,270,'F'),'mcu','Omron B3U-1000P','C231329')
add('SW2','Switch:SW_Push','SW_SPST_B3U-1000P','BOOT',{1:'BOOT',2:G},(12.4,2.9,0,'F'),'mcu','Omron B3U-1000P','C231329')
add('SW3','Switch:SW_Push','SW_SPST_B3U-1000P','RESET',{1:'EN',2:G},(37.6,2.9,180,'F'),'mcu','Omron B3U-1000P','C231329')
def led(ref,r,net,val,x,y,rr):
    add(ref,'Device:LED','LED_0603_1608Metric',val,{1:G,2:ref+'_A'},(x,y,rr,'F'),'mcu','0603 LED')
R('R22','1k','LED1','DL1_A',(5.2,14.0,0,'F'),'mcu','C21190')
R('R23','1k','LED2','DL2_A',(5.2,15.6,0,'F'),'mcu','C21190')
R('R24','1k',V3,'DL3_A',(5.2,17.2,0,'F'),'mcu','C21190')
led('DL1','R22','LED1','YESIL (LED1)',2.1,14.0,0)
led('DL2','R23','LED2','SARI (LED2)',2.1,15.6,0)
led('DL3','R24',V3,'KIRMIZI (3V3)',2.1,17.2,0)
R('R5','47k',V12,'VBUS_ADC',(13.0,14.4,180,'F'),'mcu')
R('R6','4.7k','VBUS_ADC',G,(13.0,16.0,180,'F'),'mcu')
Cc('C22','100nF','VBUS_ADC',G,(13.0,17.6,180,'F'),'mcu','C14663',mpn='0603 X7R 50V 100nF')
R('R7','10k',V3,'NTC',(13.0,19.2,0,'F'),'mcu','C25804')
Cc('C23','100nF','NTC',G,(13.0,20.8,180,'F'),'mcu','C14663',mpn='0603 X7R 50V 100nF')
add('RT1','Device:Thermistor_NTC','R_0603_1608Metric','10k NTC B3380',{1:'NTC',2:G},(25.2,28.4,90,'F'),'mcu','0603 10k NTC B25/50=3380 (NCP18XH103)','')

# ---------------- SURUCU + ENKODER ----------------
tmc={1:'OB2',2:'TMC_EN',3:G,4:'CPO',5:'CPI',6:'VCP',7:G,8:'5VOUT',9:G,10:G,11:'DIAG',12:'INDEX',13:G,14:'PDN_UART',15:V3,16:'STEP',17:'5VOUT',18:G,19:'DIR',20:G,21:'OA2',22:V12,23:'BRA',24:'OA1',26:'OB1',27:'BRB',28:V12,29:G}
add('U2','yk:TMC2209-LA','QFN-28-1EP_5x5mm_P0.5mm_EP3.7x3.7mm_TMC2209','TMC2209-LA',tmc,(17.9,33.5,180,'F'),'surucu','TMC2209-LA-T','C2150710')
R('R1','0.1','BRA',G,(15.1,42.16,270,'F'),'surucu',fp='R_1206_3216Metric',mpn='1206 %1 0.1 ohm 0.5W')
R('R2','0.1','BRB',G,(20.7,42.16,270,'F'),'surucu',fp='R_1206_3216Metric',mpn='1206 %1 0.1 ohm 0.5W')
R('R3','1k','TMC_TX','PDN_UART',(20.0,24.0,180,'F'),'surucu','C21190')
R('R4','10k','TMC_EN',V3,(26.5,24.0,90,'F'),'surucu','C25804')
add('C1','Device:C_Polarized','CP_Elec_6.3x7.7','100uF 35V',{1:V12,2:G},(10.5,28.4,270,'F'),'surucu','D6.3x7.7 dusuk ESR 100uF 35V','')
Cc('C3','10uF',V12,G,(9.2,34.7,180,'F'),'surucu',fp='C_1206_3216Metric',mpn='1206 X7R 25V 10uF')
Cc('C4','100nF',V12,G,(15.225,37.35,180,'F'),'surucu','C14663',mpn='0603 X7R 50V 100nF')
Cc('C5','100nF',V12,G,(20.575,37.35,0,'F'),'surucu','C14663',mpn='0603 X7R 50V 100nF')
Cc('C6','22nF','CPI','CPO',(22.8,32.725,270,'F'),'surucu',mpn='0603 X7R 50V 22nF')
Cc('C7','100nF','VCP',V12,(24.4,31.775,270,'F'),'surucu','C14663',mpn='0603 X7R 50V 100nF')
Cc('C8','2.2uF','5VOUT',G,(21.5,29.4,0,'F'),'surucu',mpn='0603 X7R 10V 2.2uF')
Cc('C9','100nF',V3,G,(15.6,28.9,180,'F'),'surucu','C14663',mpn='0603 X7R 50V 100nF')
add('J4','Connector_Generic:Conn_01x06','JST_PH_B6B-PH-K_1x06_P2.00mm_Vertical','MOTOR',{1:'OA2',3:'OA1',4:'OB1',6:'OB2'},(12.8,46.7,0,'F'),'surucu','JST B6B-PH-K','C131342','THT')
add('U6','yk:MT6701CT','SOIC-8_3.9x4.9mm_P1.27mm','MT6701CT-STD',{1:V3,2:V3,4:G,6:'SDA',7:'SCL',8:V3},(25,25,0,'B'),'surucu','MT6701CT-STD','C2856764')
Cc('C21','100nF',V3,G,(25.0,28.6,0,'B'),'surucu','C14663',mpn='0603 X7R 50V 100nF')
R('R14','4.7k','SDA',V3,(16.2,22.4,180,'F'),'surucu')
R('R15','4.7k','SCL',V3,(16.2,24.0,180,'F'),'surucu')

# ---------------- GUC ----------------
add('D3','Device:D_Zener','D_SMA','SMAJ15A',{1:V12,2:G},(9.3,20.1,90,'F'),'guc','SMAJ15A tek yonlu','')
add('D1','Device:D_Schottky','D_SOD-123','B5819W',{1:'VIN_BUCK',2:V12},(46.05,41.75,0,'F'),'guc','B5819W SOD-123','C8598')
Cc('C10','10uF','VIN_BUCK',G,(45.98,39.42,0,'F'),'guc',fp='C_1206_3216Metric',mpn='1206 X7R 25V 10uF')
Cc('C11','100nF','VIN_BUCK',G,(45.05,37.45,0,'F'),'guc','C14663',mpn='0603 X7R 50V 100nF')
add('U4','Regulator_Switching:TPS54202DDC','SOT-23-6','TPS54202DDC',{1:G,2:'SW',3:'VIN_BUCK',4:'FB',6:'BST'},(45.4,35.0,0,'F'),'guc','TPS54202DDCR','C191884')
Cc('C12','100nF','BST','SW',(45.7,32.5,180,'F'),'guc','C14663',mpn='0603 X7R 50V 100nF')
add('L1','Device:L','L_Sunlord_SWPA4030S','15uH',{1:V5,2:'SW'},(40.65,34.3,0,'F'),'guc','Sunlord SWPA4030S150MT','')
Cc('C13','22uF',V5,G,(35.9,30.4,270,'F'),'guc',fp='C_0805_2012Metric',mpn='0805 X5R 10V 22uF')
Cc('C14','22uF',V5,G,(39.4,30.6,0,'F'),'guc',fp='C_0805_2012Metric',mpn='0805 X5R 10V 22uF')
R('R8','100k',V5,'FB',(48.1,37.45,0,'F'),'guc')
R('R9','13.3k','FB',G,(48.35,34.9,90,'F'),'guc')
add('U5','Regulator_Linear:AP2112K-3.3','SOT-23-5','AP2112K-3.3',{1:V5,2:G,3:V5,5:V3},(33.2,25.6,0,'F'),'guc','AP2112K-3.3TRG1','C51118')
Cc('C15','10uF',V5,G,(32.35,28.4,180,'F'),'guc',mpn='0603 X5R 10V 10uF')
Cc('C16','10uF',V3,G,(36.1,25.4,270,'F'),'guc',mpn='0603 X5R 10V 10uF')

# ---------------- HABERLESME ----------------
can={1:'CANH',2:'CANL',3:V12,4:G}
add('J1','Connector_Generic:Conn_01x04','JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical','CAN+12V GIRIS',can,(3.9,21.25,270,'F'),'haberlesme','JST B4B-XH-A','C144395','THT')
add('J2','Connector_Generic:Conn_01x04','JST_XH_B4B-XH-A_1x04_P2.50mm_Vertical','CAN+12V CIKIS',can,(47.0,21.25,270,'F'),'haberlesme','JST B4B-XH-A','C144395','THT')
add('J3','Connector_Generic:Conn_01x03','JST_XH_B3B-XH-A_1x03_P2.50mm_Vertical','AUX',{1:V3,2:G,3:'AUX_SIG'},(41.3,46.34,0,'F'),'haberlesme','JST B3B-XH-A','C144394','THT')
add('J5','Connector_Generic:Conn_01x04','USB_C_Modul_4P_12x15mm','USB-C MODUL',{1:'VUSB',2:'J_DN',3:'J_DP',4:G},(27.38,35.8,0,'F'),'haberlesme','USB Type-C 4 pin baglanti karti 12x15 mm (V D- D+ G) + 4 pin 2.54 mm header','','THT')
add('U3','yk:TJA1050T','SOIC-8_3.9x4.9mm_P1.27mm','TJA1050T',{1:'CAN_TX',2:G,3:V5,4:'CAN_RXD5',6:'CANL',7:'CANH',8:'CAN_S'},(38.0,16.6,0,'F'),'haberlesme','NXP TJA1050T/CM','C6952')
Cc('C20','100nF',V5,G,(36.5,12.9,0,'F'),'haberlesme','C14663',mpn='0603 X7R 50V 100nF')
R('R10','2.2k','CAN_TX',V3,(33.0,22.8,0,'F'),'haberlesme','C4190')
R('R11','2.2k','CAN_RXD5','CAN_RX',(29.55,23.45,180,'F'),'haberlesme','C4190')
R('R12','3.9k','CAN_RX',G,(29.7,21.9,0,'F'),'haberlesme')
add('D4','Power_Protection:NUP2105L','SOT-23','NUP2105L',{1:'CANH',2:'CANL',3:G},(41.1,23.3,180,'F'),'haberlesme','NUP2105LT1G','')
R('R13','120','TERM','CANL',(37.95,23.36,90,'F'),'haberlesme',fp='R_0805_2012Metric',mpn='0805 %1 120 ohm')
add('JP1','Connector_Generic:Conn_01x02','PinHeader_1x02_P2.54mm_Vertical','120R',{1:'CANH',2:'TERM'},(41.2,26.88,270,'F'),'haberlesme','2.54mm 1x2 header + jumper','','THT')
add('D5','Power_Protection:USBLC6-2SC6','SOT-23-6','USBLC6-2SC6',{1:'USB_DP',2:G,3:'USB_DN',4:'J_DN',5:'VUSB',6:'J_DP'},(31.16,31.2,270,'F'),'haberlesme','USBLC6-2SC6','C7519')
add('D2','Device:D_Schottky','D_SOD-123','B5819W',{1:V5,2:'VUSB'},(27.4,30.9,270,'F'),'haberlesme','B5819W SOD-123','C8598')
R('R20','1k','AUX1','AUX_SIG',(20.0,25.75,0,'F'),'haberlesme','C21190')
R('R21','10k',V3,'AUX_SIG',(20.0,27.5,0,'F'),'haberlesme','C25804')
Cc('C24','1nF','AUX_SIG',G,(49.13,41.4,90,'F'),'haberlesme',mpn='0603 X7R 50V 1nF')
add('TP1','Connector:TestPoint','TestPoint_Pad_D1.0mm','AUX2',{1:'AUX2'},(19.3,21.85,0,'F'),'haberlesme','','','YOK')
# D5 iki yani ayni hat: USB_DN=J_DN, USB_DP=J_DP
for c in C.values():
    for k,v in c['pins'].items():
        c['pins'][k]={'J_DN':'USB_DN','J_DP':'USB_DP','R22_A':'DL1_A'}.get(v,v)
HOLES=[(9.5,9.5),(40.5,9.5),(9.5,40.5),(40.5,40.5)]
W=H=50.0
