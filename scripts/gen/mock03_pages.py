import re, json
R='/home/claude/work/ielts-atlas/pages/'
J=lambda t: json.dumps(t,ensure_ascii=True)[1:-1]  # same escaping as the page's JS strings
# ---------- Writing ----------
s=open(R+'mock-02-writing.html').read()
o1='The chart below shows the average cost of a monthly contract for four different mobile phones (cell phones) in a European country from January to September 2002, measured in euros.'
n1='The chart below shows the percentage of a drug company’s total sales, by region, from 2002 to 2006.'
o2='Art classes, such as painting or drawing, are important for children’s development, so they should be compulsory in high school. Do you agree or disagree?'
n2='Some school leavers choose to work or travel for a period of time instead of going directly to university. What are the advantages and disadvantages of this trend?'
o2t='Give reasons for your answer and include any relevant examples from your own knowledge or experience.'
for o,n in [(o1,n1),(o2,n2)]:
    assert o in s and J(o) in s,o[:40]
    s=s.replace(o,n).replace(J(o),J(n))
s=re.sub(r'<img class="mw-chart"[^>]*>','<img class="mw-chart" src="../images/mock/mock-03-task1-chart.webp" alt="Stacked bar chart showing the percentage of a drug company’s sales in America, Europe and Asia from 2002 to 2006. America: 41, 35, 27, 29, 30. Europe: 34, 35, 38, 34, 30. Asia: 25, 30, 35, 37, 40." width="1640" height="1120">',s,count=1)
m=re.search(r'data:"Line graph, average monthly contract cost[^"]*"',s); assert m
s=s[:m.start()]+'data:"'+J("Stacked bar chart, percentage of a drug company's total sales by region (each year adds up to 100%). 2002 / 2003 / 2004 / 2005 / 2006: America 41 / 35 / 27 / 29 / 30; Europe 34 / 35 / 38 / 34 / 30; Asia 25 / 30 / 35 / 37 / 40. Asia rises steadily and has the largest share by 2006; America falls from the largest share in 2002.")+'"'+s[m.end():]
s=s.replace('Task 1 line graph','Task 1 bar chart')
s=s.replace('mock-02','mock-03').replace('Mock Test 2','Mock Test 3').replace('MOCK TEST 2','MOCK TEST 3').replace('mock test 2','mock test 3')
assert 'Domo' not in s and 'Art classes' not in s
open(R+'mock-03-writing.html','w').write(s)
# ---------- Speaking ----------
s=open(R+'mock-02-speaking.html').read()
m=re.search(r'ENGLISITY_CUSTOM_MOCK=(\{.*?\});',s); M=json.loads(m.group(1))
M.update({"doneKey":"englisity-mock-03-speaking-done","n":3,
 "part1":[{"topic":"Home","questions":["Do you live in a house or an apartment?","What do you like most about your home?","How long have you lived there?","Would you like to move to another place in the future?"]},
          {"topic":"Flowers","questions":["Do you like flowers?","What is your favourite flower?","Do you often buy flowers?","Have you ever received flowers as a gift?","Do you think flowers are good gifts?"]}],
 "cue":"Describe a store you enjoy going to.",
 "prompts":["where the store is","what it sells","how often you go there","and explain why you enjoy going there."],
 "part3":["What are the characteristics of good customer service?","Do staff need to receive training before they serve customers?","How can companies improve their customer service?"]})
s=s[:m.start()]+'ENGLISITY_CUSTOM_MOCK='+json.dumps(M,ensure_ascii=False)+';'+s[m.end():]
s=s.replace('mock-02','mock-03').replace('Mock Test 2','Mock Test 3').replace('MOCK TEST 2','MOCK TEST 3').replace('mock test 2','mock test 3')
assert 'EnglisitySpeakingMock.show(2)' in s
s=s.replace('EnglisitySpeakingMock.show(2)','EnglisitySpeakingMock.show(3)')
assert 'countryside' not in s
open(R+'mock-03-speaking.html','w').write(s)
print('writing/speaking ok')
