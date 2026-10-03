function results = trainValidateClassifier(cfg)
%TRAINVALIDATECLASSIFIER Five damage classes using MFCC + Random Forest.

if ~isfolder(cfg.datasetDir)
    error('Dataset not found. Run main_generate_dataset.m first.');
end
if ~isfolder(cfg.resultsDir), mkdir(cfg.resultsDir); end

files = dir(fullfile(cfg.datasetDir, 'damage_*', '*.csv'));
if isempty(files)
    error('No damage-class CSV files found below %s.', cfg.datasetDir);
end

filePaths = strings(numel(files),1);
labels = strings(numel(files),1);
features = [];
for i = 1:numel(files)
    filePaths(i) = fullfile(files(i).folder,files(i).name);
    [~,acceleration,fs] = readAccelerationCsv(filePaths(i));
    currentFeatures = computeMfccFeatures(acceleration,fs,cfg);
    if isempty(features), features=zeros(numel(files),numel(currentFeatures)); end
    features(i,:) = currentFeatures;
    [~,labels(i)] = fileparts(files(i).folder);
    fprintf('Features %3d/%3d: %s\n',i,numel(files),files(i).name);
end
labels = categorical(labels);

rng(cfg.randomSeed,'twister');
partition = cvpartition(labels,'Holdout',1-cfg.trainingFraction);
%-----
temp = randperm(partition.NumObservations,partition.TrainSize)';
trainIndex=logical(zeros(partition.NumObservations,1));
trainIndex(temp)=true;
validationIndex = ~trainIndex;
%---
%trainIndex = training(partition);
%validationIndex = test(partition);


model = TreeBagger(cfg.numTrees,features(trainIndex,:),labels(trainIndex), ...
    'Method','classification','OOBPrediction','on','OOBPredictorImportance','on');
[rawPrediction,scores] = predict(model,features(validationIndex,:));
predicted = categorical(string(rawPrediction),string(categories(labels)));
actual = labels(validationIndex);

classNames = categories(labels);
confusion = confusionmat(actual,predicted,'Order',categorical(classNames,classNames));
truePositive = diag(confusion);
falsePositive = sum(confusion,1)'-truePositive;
falseNegative = sum(confusion,2)-truePositive;
support = sum(confusion,2);
precision = truePositive./max(truePositive+falsePositive,1);
recall = truePositive./max(truePositive+falseNegative,1);
f1Score = 2*precision.*recall./max(precision+recall,eps);
metricsPerClass = table(string(classNames),support,precision,recall,f1Score, ...
    'VariableNames',{'class','support','precision','recall','f1Score'});
accuracy = sum(truePositive)/sum(confusion,'all');

validationFiles = filePaths(validationIndex);
predictions = table(validationFiles,string(actual),string(predicted), ...
    'VariableNames',{'file','actualClass','predictedClass'});
writetable(metricsPerClass,fullfile(cfg.resultsDir,'metrics_per_class.csv'));
writetable(predictions,fullfile(cfg.resultsDir,'validation_predictions.csv'));
writematrix(confusion,fullfile(cfg.resultsDir,'confusion_matrix.csv'));

figure('Color','w');
confusionchart(actual,predicted,'RowSummary','row-normalized','ColumnSummary','column-normalized');
title(sprintf('Five damage classes - accuracy %.2f%%',100*accuracy));
exportgraphics(gcf,fullfile(cfg.resultsDir,'confusion_matrix.png'),'Resolution',200);
%close(gcf);

save(fullfile(cfg.resultsDir,'trained_random_forest.mat'),'model','cfg','classNames');
results = struct('model',model,'accuracy',accuracy,'metricsPerClass',metricsPerClass, ...
    'confusionMatrix',confusion,'predictions',predictions,'scores',scores);
save(fullfile(cfg.resultsDir,'validation_results.mat'),'results');
end

