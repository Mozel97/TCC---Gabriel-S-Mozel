function manifest = generateDataset(cfg)
%GENERATEDATASET Run every factor x road x speed combination and save CSV.

if ~isfolder(cfg.datasetDir), mkdir(cfg.datasetDir); end

numberOfRuns = numel(cfg.suspensionFactors) * numel(cfg.roadClasses) * numel(cfg.speedsKmh);
factor = zeros(numberOfRuns,1);
condition = strings(numberOfRuns,1);
roadClass = strings(numberOfRuns,1);
speedKmh = zeros(numberOfRuns,1);
file = strings(numberOfRuns,1);

row = 0;
for iFactor = 1:numel(cfg.suspensionFactors)
    currentFactor = cfg.suspensionFactors(iFactor);
    className = factorToClassName(currentFactor);
    classDir = fullfile(cfg.datasetDir, className);
    if ~isfolder(classDir), mkdir(classDir); end

    for iRoad = 1:numel(cfg.roadClasses)
        for iSpeed = 1:numel(cfg.speedsKmh)
            row = row + 1;
            currentRoad = cfg.roadClasses(iRoad);
            currentSpeed = cfg.speedsKmh(iSpeed);
            fprintf('[%3d/%3d] factor %.2f, road %s, %d km/h\n', ...
                row, numberOfRuns, currentFactor, currentRoad, currentSpeed);

            sim = simulateVehicle20DOF(currentSpeed, currentRoad, currentFactor, cfg);
            outputName = sprintf('seat_accel_road_%s_speed_%03dkmh.csv', currentRoad, currentSpeed);
            outputFile = fullfile(classDir, outputName);
            writetable(table(sim.time, sim.seatAcceleration, ...
                'VariableNames', {'time_s','seat_vertical_acceleration_m_s2'}), outputFile);

            factor(row) = currentFactor;
            condition(row) = className;
            roadClass(row) = currentRoad;
            speedKmh(row) = currentSpeed;
            file(row) = string(outputFile);
        end
    end
end

manifest = table(factor, condition, roadClass, speedKmh, file);
writetable(manifest, fullfile(cfg.datasetDir, 'manifest.csv'));
end

function className = factorToClassName(factor)
if abs(factor - 1.0) < eps
    className = "healthy_factor_1p0";
else
    reduction = round((1-factor)*100);
    className = sprintf("damage_%02dpct_factor_%s", reduction, strrep(sprintf('%.2f',factor),'.','p'));
end
end

