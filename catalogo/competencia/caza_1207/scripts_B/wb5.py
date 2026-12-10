import c
B='https://web.archive.org/web/2023im_/https://www.ntlabs.com.co/wp-content/uploads/'
items=[(k,B+f,'https://web.archive.org/web/2022/https://www.ntlabs.com.co/ ('+f+')','NT Labs oficial archivado '+f.split('/')[-1]) for k,f in [
 ('NLB018','2021/10/CALCIO-X-700.jpg'),('NLB016','2021/10/COLA-G-MIX-450.jpg'),('NLB014','2021/10/RED-C.jpg'),('NLB020','2021/10/COLAGENO-x-1000.jpg'),
 ('NLB048','2021/10/PSYLLIUM-1.jpg'),('NLB022','2024/04/FIBRA.jpg'),('NLB022','2022/08/Fibra.png'),('NLB016','2022/02/COLAGENO-MIX_BIOTINA_450ML.png')]]
items.append(('NLB036','https://web.archive.org/web/20250805081609im_/https://www.ntlabs.com.co/wp-content/uploads/2025/07/ORIGEN.jpg','https://web.archive.org/web/20250805081609/https://www.ntlabs.com.co/product/origen-curcuma-manzanilla-magnesio/','NT Labs oficial archivado ORIGEN'))
c.bajar(items)
