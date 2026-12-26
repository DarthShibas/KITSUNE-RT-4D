# SPDX-License-Identifier: MIT
# A made-up user.csv in the form of RadioID.net's, no real people
import random,csv,sys
random.seed(3)
F="John Michael Robert Maria Željko Jürgen José Anna Christopher-James Paul Luc Kim Hiroshi Bjørn".split()
P=[("Albany","New York","United States"),("Halfmoon","New York","United States"),("Toronto","Ontario","Canada"),("Zagreb","","Croatia"),("MÜNCHEN","Bayern","Germany"),("Seoul","","Korea, Republic of"),("Rancho Santa Margarita","California","United States"),("Kaohsiung","","Taiwan"),("London","England","United Kingdom"),("Winston-Salem","North Carolina","United States"),("Prague","","Czech Republic")]
C=[f"{a}{b}" for a in "ABCDEFGHIJKLMNOPRSTVZ" for b in ("orton","rucken","stadt","ville","burg"," Springs","ham","ston"," City","mouth")]
R="United States,Canada,Germany,Italy,Spain,Brazil,Japan,France,Poland,Netherlands".split(',')
U=[(3100002,"W2ABC","Christopher","Smith","Halfmoon","New York","United States"),(2190001,"9A1AAA","ŽELJKO","X","Zagreb","","Croatia"),(9999999,"LONGCALL9","Zed","","Seoul","","Korea, Republic of"),(1023001,"VE3AA","Lee, Jr","","Toronto","Ontario","Canada")]
seen={u[0] for u in U}
fn=F+[f"{a}{b}{c}" for a in "BCDFGHJKLMNPRST" for b in "aeiou" for c in ("n","ra","mir","lio","tte","sha","bert","dan")]
while len(U)<int(sys.argv[1]):
    base=random.choice([3100000,3110000,3120000,2620000,2340000,3020000,7240000,4400000,2080000,2220000,4500000,2600000]); i=base+random.randrange(60000)
    if i in seen: continue
    seen.add(i); p=random.choice(P) if random.random()<.1 else (random.choice(C)+random.choice(["","","er","dale"]),random.choice(["New York","Texas","Ohio","Florida"]),random.choice(R))
    U.append((i,random.choice("KWNGDIF")+random.choice("ABCDEFGHIJ")+str(random.randrange(10))+"".join(random.choice("ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(3)),random.choice(fn),"Lastname",*p))
random.shuffle(U)
w=csv.writer(open(sys.argv[2],'w',newline='')); w.writerow("RADIO_ID,CALLSIGN,FIRST_NAME,LAST_NAME,CITY,STATE,COUNTRY".split(',')); w.writerows(U)
