(function () {
  var PACKAGES = {
    economy: { name: "Economy", base: 69, rate: 0.049, leaseShare: 1, renewal: 200 },
    full: { name: "Full Service", base: 69, rate: 0.069, leaseShare: 0.75, renewal: 100 },
    premium: { name: "Premium", base: 69, rate: 0.089, leaseShare: 0.5, renewal: 0 }
  };

  function money(value) {
    return value.toLocaleString("en-US", { style: "currency", currency: "USD" });
  }

  function numberValue(id) {
    var field = document.getElementById(id);
    if (!field) return 0;
    var parsed = parseFloat(field.value);
    return isFinite(parsed) ? parsed : 0;
  }

  function checked(id) {
    var field = document.getElementById(id);
    return !!(field && field.checked);
  }

  function setText(id, text) {
    var node = document.getElementById(id);
    if (node) node.textContent = text;
  }

  function calculate() {
    var rent = Math.max(0, numberValue("calc-rent"));
    var units = Math.max(0, numberValue("calc-units"));
    var vacancyDays = Math.max(0, numberValue("calc-vacancy"));
    var hours = Math.max(0, numberValue("calc-hours"));
    var hourly = Math.max(0, numberValue("calc-hourly"));
    var maintenance = Math.max(0, numberValue("calc-maintenance"));
    var missedRent = Math.max(0, numberValue("calc-missed"));
    var packageKey = (document.getElementById("calc-package") || {}).value || "full";
    var pack = PACKAGES[packageKey] || PACKAGES.full;
    var includeLease = checked("calc-include-lease");
    var includeRenewal = checked("calc-include-renewal");

    var vacancyCost = units * rent * (vacancyDays / 30);
    var timeCost = hours * 12 * hourly;
    var selfTotal = vacancyCost + timeCost + maintenance + missedRent;

    var monthlyFeePerUnit = pack.base + pack.rate * rent;
    var annualManagement = monthlyFeePerUnit * 12 * units;
    var leasingFee = includeLease ? pack.leaseShare * rent * units : 0;
    var renewalFee = includeRenewal ? pack.renewal * units : 0;
    var roviraTotal = annualManagement + leasingFee + renewalFee;
    var difference = selfTotal - roviraTotal;

    setText("calc-out-vacancy", money(vacancyCost));
    setText("calc-out-time", money(timeCost));
    setText("calc-out-maintenance", money(maintenance));
    setText("calc-out-missed", money(missedRent));
    setText("calc-out-self", money(selfTotal));
    setText("calc-out-monthly", money(monthlyFeePerUnit) + " per unit");
    setText("calc-out-management", money(annualManagement));
    setText("calc-out-lease", includeLease ? money(leasingFee) : "Not included");
    setText("calc-out-renewal", includeRenewal ? money(renewalFee) : "Not included");
    setText("calc-out-rovira", money(roviraTotal));
    setText(
      "calc-out-difference",
      difference >= 0
        ? money(difference) + " lower estimated annual cost with " + pack.name
        : money(Math.abs(difference)) + " higher estimated annual cost with " + pack.name
    );
    setText(
      "calc-out-package",
      pack.name + ": $" + pack.base + " + " + (pack.rate * 100).toFixed(1) + "% of monthly rent"
    );
  }

  function bind() {
    var form = document.getElementById("management-cost-calculator-form");
    if (!form) return;
    form.addEventListener("input", calculate);
    form.addEventListener("change", calculate);
    form.addEventListener("submit", function (event) {
      event.preventDefault();
      calculate();
    });
    calculate();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", bind);
  } else {
    bind();
  }
})();
