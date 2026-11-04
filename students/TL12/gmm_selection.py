"""TL12: actual 1D GMM candidate fits, nominal BIC and validation log-density.

K=1,2,3 on SAME training spend/100; separate validation values NEVER fit.
Validation is used to compare/tune, so it is not an untouched final test.
Small samples/mixture assumptions limit BIC. math is standard-library only.
"""
import math

training = [1,1,2,2,7,7,8,8,4]
validation = [1.1,1.8,7.2,7.9,4.3]
iterations = 12
variance_floor = 0.25
two_component_start = "separated"


def log_scores(value,model):
    return [math.log(model["weights"][k]) - 0.5 * (
        math.log(2*math.pi*model["variances"][k])
        + (value-model["means"][k])**2/model["variances"][k]) for k in range(len(model["means"]))]


def responsibilities(value,model):
    logs = log_scores(value,model)
    shift = max(logs)
    scores = [math.exp(score-shift) for score in logs]
    return [score/sum(scores) for score in scores]


def log_likelihood(data,model):
    total = 0
    for value in data:
        logs = log_scores(value,model)
        shift = max(logs)
        total += shift + math.log(sum(math.exp(score-shift) for score in logs))
    return total


def fit_gmm(data,initial_means,steps,floor):
    if not data or not initial_means:
        return None
    count = len(initial_means)
    model = {"means":initial_means.copy(),"variances":[4]*count,"weights":[1/count]*count}
    history = [log_likelihood(data,model)]
    for _ in range(steps):
        rows = [responsibilities(value,model) for value in data]
        masses = [sum(row[k] for row in rows) for k in range(count)]
        if any(mass == 0 for mass in masses):
            return None
        means, variances, weights = [],[],[]
        for k in range(count):
            mean = sum(rows[i][k]*data[i] for i in range(len(data)))/masses[k]
            variance = sum(rows[i][k]*(data[i]-mean)**2 for i in range(len(data)))/masses[k]
            means.append(mean)
            variances.append(max(variance,floor))
            weights.append(masses[k]/len(data))
        model = {"means":means,"variances":variances,"weights":weights}
        history.append(log_likelihood(data,model))
    return {"model":model,"history":history,"rows":[responsibilities(x,model) for x in data]}


def nominal_bic(log_likelihood_value,n,k):
    if n == 0:
        return None
    parameters = 3*k-1  # K means + K variances + (K-1) independent weights.
    return -2*log_likelihood_value + parameters*math.log(n)


def candidate_report(train,valid,steps,floor,start):
    starts = [[4.5],[2,7] if start == "separated" else [4.5,4.5],[1,4,7.5]]
    reports = []
    for initial in starts:
        k = len(initial)
        fitted = fit_gmm(train,initial,steps,floor)
        if fitted is None:
            reports.append({"k":k,"fit":None,"train_ll":None,"parameters":3*k-1,"bic":None,"validation_mean_ll":None})
            continue
        train_ll = fitted["history"][-1]
        valid_ll = None if len(valid)==0 else log_likelihood(valid,fitted["model"])/len(valid)
        reports.append({"k":k,"fit":fitted,"train_ll":train_ll,"parameters":3*k-1,
                        "bic":nominal_bic(train_ll,len(train),k),"validation_mean_ll":valid_ll})
    return reports


reports = candidate_report(training,validation,iterations,variance_floor,two_component_start)
for row in reports:
    print("K",row["k"],"train LL",row["train_ll"],"parameters",row["parameters"],
          "nominal BIC",row["bic"],"validation mean LL",row["validation_mean_ll"])
    if row["fit"] is not None:
        print("Fitted parameters:",row["fit"]["model"])
print("Lower nominal BIC / higher validation mean log-density support comparison on this same feature scale.")
print("They do not establish useful customer categories; no BIC comparison with DBSCAN is defined here.")
