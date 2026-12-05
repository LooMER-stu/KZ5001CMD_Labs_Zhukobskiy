%% Step 1 - Membership functions for type of dirt

% Each column represents one membership function.
% interp1 joins the points we specify with straight lines.
d = (0:0.1:10)';
dirt = [interp1([0 3 5 10],   [1 1 0 0],   d), ...
    interp1([0 3 5 7 10], [0 0 1 0 0], d), ...
    interp1([0 4 6 7.5 10], [0 0 1 0 0], d), ...
    interp1([0 6 8 10],   [0 0 1 1],   d)];

figure('Color','w');
plot(d,dirt,'LineWidth',2);
xlabel('Type of dirt');
ylabel('Membership');
title('Membership functions for type of dirt');
legend('Small greasy','Medium','Greasy','Large greasy','Location','best');
xlim([0 10]); ylim([0 1.05]); grid on;
exportgraphics(gcf,'Figure12.png','Resolution',200);

%% Step 2 - Membership functions for washing time

t = (0:0.1:60)';
shortTime = interp1([0 10 20 60],    [1 1 0 0],   t);
mediumTime = interp1([0 10 25 40 60],[0 0 1 0 0], t);
longTime = interp1([0 22 40 58 60],  [0 0 1 0 0], t);
veryLongTime = interp1([0 44 56 60], [0 0 1 1],   t);

figure('Color','w');
plot(t,[shortTime mediumTime longTime veryLongTime],'LineWidth',2);
xlabel('Washing time (minutes)');
ylabel('Membership');
title('Membership functions for washing time');
legend('Short','Medium','Long','Very long','Location','best');
xlim([0 60]); ylim([0 1.05]); grid on;
exportgraphics(gcf,'Figure13.png','Resolution',200);

%% Step 3 - Fuzzification of Shila's inputs

dirtiness = 6.5;
dirtType = 7;

% At 6.5, the active dirtiness sets from Basic a are Large and Very Large.
large = (7.5 - dirtiness) / (7.5 - 4.9);
veryLarge = (dirtiness - 4.9) / (7.8 - 4.9);

% At 7, the active dirt-type sets are Greasy and Large greasy.
greasy = (7.5 - dirtType) / (7.5 - 6);
largeGreasy = (dirtType - 6) / (8 - 6);

fprintf('Dirtiness: Low = 0, Medium = 0, Large = %.4f, Very Large = %.4f\n', ...
    large,veryLarge);
fprintf('Dirt type: Small greasy = 0, Medium = 0, Greasy = %.4f, Large greasy = %.4f\n', ...
    greasy,largeGreasy);

%% Step 4 - Evaluate the two rules using AND = minimum

rule1 = min(large,greasy);            % Rule 1 activates Long
rule2 = min(veryLarge,largeGreasy);   % Rule 2 activates Very long

fprintf('Rule 1 = %.4f, Rule 2 = %.4f\n',rule1,rule2);

%% Step 5 - Clip, aggregate and calculate the centroid

clippedLong = min(longTime,rule1);
clippedVeryLong = min(veryLongTime,rule2);
aggregated = max(clippedLong,clippedVeryLong);

% Corners of the upper boundary for Shila's test.
corners = [22 28 48 50 60];
heights = interp1(t,aggregated,corners);

% Calculate the area and first moment of each straight-sided section.
left = corners(1:end-1);
width = diff(corners);
h0 = heights(1:end-1);
h1 = heights(2:end);

areas = width .* (h0 + h1) / 2;
moments = left .* areas + width.^2 .* (h0 + 2*h1) / 6;
washingTime = sum(moments) / sum(areas);

fprintf('Total area = %.4f\n',sum(areas));
fprintf('Total first moment = %.4f\n',sum(moments));
fprintf('Final washing time = %.2f minutes\n',washingTime);

figure('Color','w');
plot(t,clippedLong,'--','LineWidth',1.5);
hold on;
plot(t,clippedVeryLong,'--','LineWidth',1.5);
plot(t,aggregated,'k','LineWidth',2.5);
xline(washingTime,':r','LineWidth',2);
xlabel('Washing time (minutes)');
ylabel('Membership');
title(sprintf('Aggregated output: centroid = %.2f minutes',washingTime));
legend('Clipped Long','Clipped Very long','Aggregated output', ...
    'Centroid','Location','best');
xlim([0 60]); ylim([0 0.7]); grid on;
exportgraphics(gcf,'Figure14.png','Resolution',200);