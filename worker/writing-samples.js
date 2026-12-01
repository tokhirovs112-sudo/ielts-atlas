// Essays written for Englisity at known levels, used by the live self-test (GET /api/writing-check?selftest=N)
// to check that the AI marks realistically: 0-2 Task 2 at about 5, 6.5 and 8; 3-5 Task 1 (doctors' pay chart)
// at about 5.5, 6.5 and 7.5; 6 a typical Task 2 at about 6. Items without "task" are Task 2 on SAMPLE_QUESTION.
export const SAMPLE_QUESTION = "In many parts of the world, children and teenagers are committing more crimes. Why is this the case? What can be done to solve this problem?";

export const T1_QUESTION = 'The graph below shows the annual pay (in thousands of US dollars) for doctors and other workers in seven countries in 2004. Summarise the information by selecting and reporting the main features, and make comparisons where relevant.';
export const T1_DATA = 'Horizontal bar chart, annual pay in thousands of US dollars, 2004 (values read from the bars). Other workers / doctors: France 30 / 70; Italy 20 / 60; Czech Republic 20 / 63; Germany 20 / 62; Finland 25 / 50; Switzerland 40 / 70; the US 45 / 120.';

export const SAMPLES = [
  {
    level: "about 5",
    essay: `Nowadays, crime of young people is become very big problem in many country. In this essay I will explain the reasons and give some solutions.

First of all, the main reason is parents. Parents are very busy with they work and they dont have time for their childs. So children is alone and they do what they want. Also internet is very bad for children because there is many violence games and films. Children see this and they want do the same things in real life. For example my neighbour son play games all day and he is very angry person.

Another reason is friends. If a teenager have bad friends he will be bad too. Bad friends can say to steal something from shop and teenager will do it because he want to be cool.

To solve this problem, goverment must do something. Goverment should make more strong punishment for young criminals, so they will be afraid. Also schools must teach children about crime is bad. Parents also should spend more time with their children and control what they are watching in internet.

In conclusion, there are many reasons of youth crime like parents, internet and friends. But if goverment, schools and parents work together, this problem can be solve and our society will be more safe for everybody in the future I think.`
  },
  {
    level: "about 6.5",
    essay: `In recent years, the number of crimes committed by young people has risen in many countries. This essay will discuss the main causes of this trend and suggest some measures that could reduce it.

One of the main reasons for youth crime is a lack of parental supervision. In many families both parents work long hours, so children spend a lot of time without adult guidance. As a result, they may join groups of older teenagers who encourage them to break the law. Another important factor is the influence of the media. Violent films and video games often show crime as exciting and rarely show its consequences, which can make young people think that such behaviour is normal.

There are several ways to tackle this problem. Firstly, governments could fund more youth centres and sports clubs where teenagers can spend their free time in a safe and productive way. This would keep them away from the streets and help them to develop useful skills. Secondly, schools should work more closely with parents. For instance, teachers could inform families early when a student starts missing classes or behaving badly, so that problems are dealt with before they become serious. Finally, instead of only punishing young offenders, the justice system should offer education and training programmes that help them return to normal life.

In conclusion, youth crime is mainly caused by weak family supervision and negative media influence. However, with better leisure facilities, closer cooperation between schools and parents, and a focus on rehabilitation, it can be significantly reduced.`
  },
  {
    level: "about 8",
    essay: `Rising rates of juvenile crime have become a concern in many societies. While the causes are complex, I would argue that they stem largely from social and economic disadvantage, and that the most effective responses are preventive rather than punitive.

The first and arguably most significant cause is deprivation. Teenagers growing up in poverty often have limited access to good schools and few realistic prospects of stable employment, so petty theft or involvement in gangs may appear to offer both income and a sense of belonging. Closely linked to this is the erosion of supervision at home: when parents work irregular shifts or households are disrupted by divorce, young people can drift into unstructured lives with no adult to set boundaries. A further, more recent factor is social media, which can glamorise reckless behaviour and allow peer pressure to operate around the clock.

Addressing these causes requires action at several levels. Governments should invest in early intervention, such as mentoring schemes and well-equipped youth centres in disadvantaged neighbourhoods, since diverting a child from crime is far cheaper than imprisoning an adult. Schools, too, have a role to play; vocational courses and apprenticeships give less academic students a credible alternative to the street. Finally, the justice system should treat first-time young offenders through restorative programmes, in which they confront the harm they have caused, rather than exposing them to hardened criminals in detention centres.

In summary, youth crime is primarily a symptom of disadvantage and weakened social bonds. Tackling it therefore depends less on harsher sentences than on sustained investment in families, education and opportunities for the young.`
  },
  {
    level: "about 5.5", task: 1, question: T1_QUESTION, data: T1_DATA,
    essay: `The graph show the annual pay for doctors and other workers in seven country in 2004.

In France doctors get 70 thousand dollars and other workers get 30. In Italy doctors get 60 and other workers get 20. In Czech Republic doctors is 63 and workers is 20. In Germany is similar, doctors 62 and workers 20. Finland doctors get 50 thousand and the other workers get 25 thousand dollars, this is the lowest for doctors. In Switzerland the doctors get 70 and other workers 40.

The US is the most highest, doctors get 120 thousand dollars and the other workers get 45 thousand. It is very big different.

In conclusion, doctors get more money than other workers in all countries and the US pay most money for doctors and workers.`
  },
  {
    level: "about 6.5", task: 1, question: T1_QUESTION, data: T1_DATA,
    essay: `The bar chart shows how much money doctors and other workers earned per year in seven countries in 2004. The figures are in thousands of US dollars.

Overall, doctors earned much more than other workers in all of the countries. The US had the highest salaries for both doctors and other workers.

In the US, doctors earned 120 thousand dollars, which was the highest figure in the chart. Doctors in France and Switzerland got 70 thousand dollars, and in the Czech Republic and Germany they earned a little bit more than 60 thousand. Italian doctors earned 60 thousand dollars. The lowest salary for doctors was in Finland with 50 thousand dollars.

On the other hand, other workers earned much less money. In the US they earned about 45 thousand and in Switzerland 40 thousand. In France the salary was 30 thousand dollars and in Finland it was 25 thousand. Workers in Italy, Czech Republic and Germany earned the lowest salary, only 20 thousand dollars. So, the difference between doctors and other workers was biggest in the US.`
  },
  {
    level: "about 7.5", task: 1, question: T1_QUESTION, data: T1_DATA,
    essay: `The bar chart compares the annual earnings of doctors and other workers in seven countries in 2004, measured in thousands of US dollars.

Overall, doctors were paid considerably more than other workers in every country, typically earning two to three times as much. The United States stood out, offering the highest salaries to both groups, and the gap between the two was also widest there.

Looking at doctors first, American physicians earned around $120,000 a year, almost double the figure in France and Switzerland, where doctors received about $70,000. Doctors in the Czech Republic, Germany and Italy were paid slightly less, at between roughly $60,000 and $63,000, while Finland had the lowest figure, at just $50,000.

Turning to other workers, salaries were far lower and varied less. Employees in the US and Switzerland were the best paid, earning approximately $45,000 and $40,000 respectively. French workers received around $30,000 and Finnish workers $25,000, whereas those in Italy, the Czech Republic and Germany earned the least, at about $20,000 each. Notably, Finland had the smallest gap between the two groups, with doctors earning only twice as much as other workers.`
  },
  {
    level: "about 6",
    essay: `Nowadays, the crime rate among young people is increasing in many countries. There are several reasons for this problem and I will discuss them and suggest some solutions in this essay.

To begin with, one of the main reason is the lack of attention from parents. Most of parents work all day to earn money, so they do not have enough time to talk with their children. As a result, teenagers feel lonely and they start to spend time with bad companies on the streets. Moreover, social media and violent video games have a negative effect on young people. For example, many games show stealing cars or fighting as something normal and cool, and children can copy this behaviour in real life.

However, there are some ways to solve this problem. Firstly, parents should spend more time with their kids and know who are their friends. Even one hour in a day can make a big difference. Secondly, the government should build more sport centres and organise free courses for teenagers, so they can spend their free time in useful way. In addition, schools can invite police officers to explain children what happens to people who break the law.

In conclusion, youth crime is caused mainly by lack of parents control and bad influence of media. I believe that if parents, government and schools work together, the number of crimes among young people will decrease.`
  }
];
