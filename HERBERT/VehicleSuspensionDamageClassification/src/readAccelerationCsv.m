function [time, acceleration, sampleRate] = readAccelerationCsv(file)
%READACCELERATIONCSV Read and validate time x seat-acceleration CSV data.

data = readtable(file);
if width(data) < 2
    error('CSV %s must contain at least two columns.', file);
end
time = double(data{:,1});
acceleration = double(data{:,2});
valid = isfinite(time) & isfinite(acceleration);
time = time(valid);
acceleration = acceleration(valid);
if numel(time) < 3 || any(diff(time) <= 0)
    error('CSV %s has an invalid or non-increasing time column.', file);
end
dt = median(diff(time));
if max(abs(diff(time)-dt)) > max(1e-9,1e-3*dt)
    warning('Nonuniform time spacing in %s; using the median sample interval.', file);
end
sampleRate = 1/dt;
end

