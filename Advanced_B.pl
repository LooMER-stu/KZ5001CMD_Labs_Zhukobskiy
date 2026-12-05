
isa(julia, ai_researcher).
isa(shila, ai_researcher).
isa(cornelius, ai_researcher).
isa(chenlu, ai_researcher).
isa(ai_researcher, researcher).

works_at(julia, coventry_university).
works_at(cornelius, coventry_university).
works_at(chenlu, shape).
works_at(shila, shape).

leads(diane, coventry_university).
leads(tat, shape).

develops(coventry_university, fall_detection_module).
develops(shape, communication_modules).

average_annual_pay_gbp(coventry_university, 40000).
average_annual_pay_gbp(shape, 35000).

joins(researcher, ieee).
joins(Member, Organisation) :-
    isa(Member, Parent),
    joins(Parent, Organisation).

supports(Leader, Person) :-
    leads(Leader, Partner),
    works_at(Person, Partner).

team_module(Person, Module) :-
    works_at(Person, Partner),
    develops(Partner, Module).
