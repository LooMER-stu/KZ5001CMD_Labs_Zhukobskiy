% isa: general facts 
isa(swimmer,olympians). 
isa(athlete,olympians).
isa('long jumper',athlete).
isa(freestyler, swimmer).
% isa: specific facts 
isa(shila,freestyler).
isa(mark, 'long jumper').
compete_for(olympians, gold).
% programs: specific facts 
eats(swimmer, rice).
eats(athlete,pasta).
% represent general facts 
represent(olympians,countries).
% eats: rule 
eats(Person,Food) :- isa(Person,Type), eats(Type,Food). 
% compete_for: rule 
compete_for(Person,Medal) :- isa(Person,Type), compete_for(Type,Medal).
% represent: rule 
represent(Person,Team) :- isa(Person,Type), represent(Type,Team).
