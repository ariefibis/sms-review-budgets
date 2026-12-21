from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
import csv
for font,file in [('body','Serif'),('bold','Sans-Bold'),('sans','Sans')]:
    fm.registerFont(TTFont(font,'/usr/share/fonts/truetype/dejavu/DejaVu'+file+'.ttf'))
c=Canvas('Spam-Review-Budgets.pdf',pagesize=(595,842))
title='What a spam score misses'
sub='Measuring template coverage under fixed SMS review budgets'
c.setTitle(title+' — '+sub)
c.setAuthor('Mohammed Arief')
ink='#142E46'; teal='#007468'; gray='#486073'; orange='#B64B21'
def label(x,y,s,f='sans',size=9,color=ink):
    assert x+fm.stringWidth(s,f,size)<558,s
    c.setFillColor(color);c.setFont(f,size);c.drawString(x,y,s)
def rule(y):
    c.setStrokeColor('#A6C2C6');c.setLineWidth(.6);c.line(48,y,547,y)
def page(i,section,t):
    global y
    if i>1: end()
    label(48,800,'AI SECURITY     /     RESEARCH PREPRINT                                      '+section.upper(),'bold',9,teal)
    rule(784);label(48,34,'Mohammed Arief     /     Version 1.0     /     22 December 2026     /     Not peer reviewed','sans',8,gray)
    label(510,34,str(i)+'   /   5','bold',9);rule(51)
    label(48,740,t,'bold',24);y=716
def end():
    print(y)
    assert y>47
    c.showPage()
def p(s,small=False):
    global y
    a=Paragraph(s,ParagraphStyle('text',fontName='sans' if small else 'body',fontSize=8.6 if small else 10.7,leading=12 if small else 16,textColor=gray if small else ink))
    y-=a.wrap(499,800)[1];a.drawOn(c,48,y);y-=11
def h(s):
    global y
    y-=18;label(48,y,s,'bold',13,teal);y-=10
def table(rows,widths):
    global y
    for i,row in enumerate(rows):
        y-=21
        c.setFillColor(ink if not i else '#EAF4F3' if i%2 else '#F5F7FA');c.rect(48,y,499,21,fill=1,stroke=0)
        x=55
        for val,w in zip(row.split('|'),widths):
            label(x,y+7,val,'bold' if not i else 'sans',9,'white' if not i else ink);x+=w
    y-=9
page(1,'SMS triage',title)
label(48,y,sub,'sans',14,teal);y-=30
p('Mohammed Arief   ·   Independent Cybersecurity Researcher, Australia<br/>ORCID 0009-0006-6918-4532   /   Exploratory study   /   AI assistance disclosed on page 5',True)
h('Abstract')
p('An analyst opens fifty messages and finds spam in every one. How many different problems has the analyst seen? The answer depends on how often the same message returns with small changes. A high precision score gives no answer to that question.')
p('This study replays five review queues from 5,574 labelled SMS messages. A character-based logistic regression model achieved higher mean average precision than a word model, yet surfaced fewer distinct spam groups in the first fifty positions per queue. A second pass over the rankings deferred messages similar to those already selected. Across 250 reviews, this raised coverage from 123 to 228 of 446 spam groups for the character model. Removing identical texts alone reached 150. All three queues contained only spam at that depth.')
p('The apparent advantage depended on how far reviewers read. At twice the budget, similarity deferral exposed 54 legitimate messages to review, compared with zero in score order. A stricter definition of a group also changed which threshold covered the most groups. These results concern textual variety in one historical collection. The experiment cannot identify senders or establish how many attacks an analyst would prevent.')
h('The decision behind the metric')
p('Suppose a team wants one representative example of each recurring message so it can investigate new wording. Reading a second copy of an offer may add little. A team estimating how many people received the offer would have a reason to count every copy. The same ranked list can serve one task well and the other poorly.')
p('Two questions guide the analysis. Does the model with better message ranking also surface more distinct spam templates at a fixed depth? When a queue favours variety, how quickly do legitimate messages enter review? The comparison holds classifier scores fixed while changing the order in which a reviewer sees them.')
page(2,'Study design','Defining a repeat')
h('Evidence and related work')
p('Almeida and colleagues examined duplicates in SMS filtering [1, 2]. Tang and colleagues studied spam campaigns using richer evidence [3]. This study has text and binary labels alone. It uses a group of related texts as a proxy for a template. Two offers from different senders may share a template, and a single sender may use many templates.')
p('Diversifying a ranked list has a long history in information retrieval. Maximal marginal relevance balances relevance and novelty [4]. Here the comparison uses a simpler threshold rule. The contribution is a paired audit of review yield and legitimate-message exposure at each queue depth. Neither deduplication nor diversity ranking is claimed as a new algorithm.')
h('Data and evaluation units')
p('The experiment uses a public mirror [5] of the SMS Spam Collection [1]. The pinned file contains 747 spam and 4,827 legitimate messages. All rows remain in the experiment, including repeated texts. The row count refers to this file. Its checksum is recorded in the analysis script. The study has no reliable delivery timeline, sender identity or review history.')
p('For grouping only, lowercase each message, replace every run of digits with a space-delimited NUM token, and take the set of word tokens, including single characters. Connect two messages when the size of their token intersection divided by the size of their union is at least 0.65. Two messages without tokens remain separate singletons. Connected components define the groups. A chain can join two endpoints that share little vocabulary.')
p('This produces 4,878 groups, including 446 containing spam. The largest group has 39 rows. No component contains both labels. Label purity is a property of this sample and does not validate the boundaries. A second graph raises the threshold to 0.85 to test sensitivity to a narrower definition of a repeat.')
h('Holding out whole groups')
p('Five shuffled, approximately stratified folds keep each 0.65 component intact (seed 42). Each test queue contains 1,114 or 1,115 messages, with 149 or 150 spam examples in 89 or 90 groups. Each row is scored once out of fold. The graphs use the entire corpus to define the split and endpoints. Group identifiers never enter the classifier or queue policy. Texts from a common source could still appear in separate folds.')
page(3,'Methods','From scores to a queue')
h('Two classifiers, six ways to order each batch')
p('In each training fold, fit separate term frequency–inverse document frequency (TF–IDF) representations for words and character sequences of lengths three to five. Both lowercase raw text, drop features seen in fewer than two training documents and use L2 row normalisation. The word model ignores one-character tokens. Each uses L2-regularised logistic regression with C = 1, liblinear and a limit of 1,000 iterations. Sort by decreasing decision score, keeping file order for ties.')
p('Score order is the reference. Exact deferral keeps the first occurrence of each raw string. Masked deferral uses the lowercased text with digit runs replaced as on page 2, retaining punctuation. Both move repeats behind all first occurrences in their original relative order.')
p('Similarity deferral scans the same ranking. Accept the next message if its cosine similarity to every accepted message is below the threshold. Otherwise move it to the tail. Deferred items do not block later messages. The three thresholds are 0.60, 0.75 and 0.90. A lower threshold defers more aggressively. Computation stops after 100 acceptances or after exhausting the batch, with deferred messages available to fill any shortfall.')
p('The queue uses a separate character TF–IDF vocabulary fitted to the unlabelled test batch, with the same character settings as above. This assumes simultaneous access to the batch. A streaming system would need a different test. The scorer never trains on that batch.')
h('Counting what a reviewer encounters')
p('For each fold and depth k from 1 to 100, count the distinct components represented by spam among the first k messages (G), and count legitimate messages in those positions (H). Each spam component contributes at most once. Across five folds, 5k = G + H + R, where R counts subsequent spam reviews from already encountered groups. A legitimate review is an exposure to inspection, not a blocking decision.')
p('Sum the three counts across folds. Because components cannot cross folds, G is also the number of distinct spam components encountered overall. Report average precision on the original full ranking, averaged equally over folds. The analysis is exploratory. The highlighted depths and thresholds are illustrative, with no independent tuning set or preregistered primary comparison.')
page(4,'Findings','The cost of reading deeper')
p('The character model led on mean average precision (0.9824 versus 0.9682). In score order it covered fewer groups at depth 50 in every fold. The paired counts were 27/30, 23/26, 23/26, 23/26 and 27/28 (character/word). Both models put 250 spam messages into those 250 slots.')
table(['Queue policy|Char G50|Word G50|Char G100|Char H100|Word G100|Word H100','Score order|123|136|271|0|279|4','Exact|150|160|320|2|316|6','Masked|152|163|333|3|324|13','Cosine 0.90|194|199|394|14|378|32','Cosine 0.75|228|229|415|54|398|72','Cosine 0.60|244|244|415|78|402|92'],[98,63,67,66,65,68,68])
p('Table 1. Totals across five queues. G counts spam groups and H counts legitimate messages. At depth 50 all H values are zero except one legitimate message for the word model at 0.60.',True)
rows=list(csv.DictReader(open('results.csv')))
for offset,key,limit,name in [(0,'found',450,'Spam groups seen'),(263,'ham',80,'Legitimate messages seen')]:
    x=70+offset;top=y-28
    label(x,y-9,name,'bold',10)
    for v in [0,limit//2,limit]:
        yy=top-110+110*v/limit
        label(x-22,yy-3,str(v),'sans',8);c.setStrokeColor('#CEDCE2');c.setLineWidth(.6);c.line(x,yy,x+210,yy)
    for q,col in [('0.6',orange),('0.75',teal),('score',ink)]:
        vals=[0]*101
        for r in rows:
            if r['model']=='char' and r['policy']==q:vals[int(r['budget'])]+=int(r[key])
        path=c.beginPath();path.moveTo(x,top-110)
        for k in range(1,101):path.lineTo(x+2.1*k,top-110+110*vals[k]/limit)
        c.setStrokeColor(col);c.setLineWidth(1.8);c.drawPath(path)
    for k in [0,25,50,75,100]:label(x+2.1*k-5,top-151,str(k),'sans',8)
y-=173
for x,q,col in [(48,'Score order',ink),(155,'Cosine 0.75',teal),(264,'Cosine 0.60',orange)]:label(x,y,q,'bold',9,col)
y-=10
p('Figure 1. Character model. Horizontal axes show reviews per queue. Vertical axes sum all five folds. Curves coincide where policies yield identical counts.',True)
p('At 0.75 the character queue gained 21, 22, 18, 24 and 20 groups over score order at depth 50. At depth 100, moving from 0.75 to 0.60 bought no additional groups in total. It exchanged 24 repeat spam reviews for 24 legitimate reviews. Equal totals need not represent the same individual groups.')
page(5,'Interpretation','What counts as useful variety?')
h('The choice of endpoint can reverse the comparison')
p('At depth 50, exact deferral and cosine 0.75 both surfaced 250 distinct spam strings for the character model. At the 0.65 grouping threshold they covered 150 and 228 groups. At 0.85 they covered 180 and 248. If a team values only distinct strings, exact deferral already meets that goal at this depth.')
p('At depth 100, cosine 0.75 covered 415 groups against 394 for cosine 0.90. With the stricter 0.85 graph, the ordering reversed to 440 against 447. The latter policy also exposed 40 fewer legitimate messages. Before selecting a threshold, a team needs examples of which wording changes actually warrant a separate investigation.')
h('Limits and a prospective test')
p('Both the intervention and the outcome reward lexical differences. Their agreement may exaggerate the value to a human reviewer. The folds share training data, and the 100 queue depths are nested. Neither the folds nor the 6,000 output rows are independent replications. These are descriptive contrasts on one historical corpus. They cannot establish current fraud prevalence, analyst time saved or performance on modern phishing.')
p('A follow-up could freeze the policy on an earlier time window and evaluate a later batch. Two reviewers blinded to queue order could independently decide whether each pair requires a different response. Record disagreements, review time and legitimate-message exposure. Compare queues at equal minutes and a predeclared exposure limit before deploying any policy.')
h('Transparency')
p('OpenAI ChatGPT designed and implemented the analysis, executed it, drafted the manuscript and prepared the figure. The named researcher requested the study. Independent human validation and peer review have not been completed. No raw messages are reproduced. The supplement contains the code, pinned input digest and aggregate results.',True)
h('References')
for s in ['[1] T. Almeida and J. Hidalgo (2011). SMS Spam Collection. UCI Machine Learning Repository. doi.org/10.24432/C5CC84','[2] T. Almeida, J. M. Hidalgo and T. Silva (2013). Towards SMS Spam Filtering: Results under a New Dataset. International Journal of Information Security Science 2(1), 1–18. dergipark.org.tr/en/pub/ijiss/article/167834','[3] S. Tang et al. (2022). Clues in Tweets: Twitter-Guided Discovery and Analysis of SMS Spam. ACM CCS. doi.org/10.1145/3548606.3559351','[4] J. G. Carbonell and J. Goldstein (1998). The Use of MMR, Diversity-Based Reranking for Reordering Documents and Producing Summaries. SIGIR. doi.org/10.1145/290941.291025','[5]  K. Markham. PyCon 2016 tutorial, data/sms.tsv. github.com/justmarkham/pycon-2016-tutorial/blob/master/data/sms.tsv (Git blob 02462fc99afb936b869333c27668d872b252c811).']:
    p(s,True);y+=7
end();c.save()
