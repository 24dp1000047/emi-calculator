from flask import Flask, request, jsonify

app = Flask(__name__)


def compute_emi(principal: float, annual_rate: float, years: int):
    n = years * 12
    r = (annual_rate / 12) / 100

    if r == 0:
        emi = principal / n
    else:
        emi = principal * r * (1 + r) ** n / ((1 + r) ** n - 1)

    total_payment = emi * n
    total_interest = total_payment - principal

    schedule = []
    balance = principal
    year_principal = 0.0
    year_interest = 0.0

    for month in range(1, n + 1):
        interest_portion = balance * r
        principal_portion = emi - interest_portion
        balance -= principal_portion
        year_principal += principal_portion
        year_interest += interest_portion

        if month % 12 == 0 or month == n:
            schedule.append({
                "year": (month + 11) // 12,
                "principal": round(year_principal, 2),
                "interest": round(year_interest, 2),
                "balance": round(max(balance, 0), 2),
            })
            year_principal = 0.0
            year_interest = 0.0

    return {
        "emi": round(emi, 2),
        "totalPayment": round(total_payment, 2),
        "totalInterest": round(total_interest, 2),
        "principal": principal,
        "schedule": schedule,
    }


@app.route("/api/calculate", methods=["POST"])
def calculate():
    data = request.get_json(silent=True) or {}

    try:
        principal = float(data.get("principal", 0))
        annual_rate = float(data.get("rate", 0))
        years = int(data.get("years", 0))
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid input. Provide numeric principal, rate, and years."}), 400

    if principal <= 0 or years <= 0 or annual_rate < 0:
        return jsonify({"error": "principal and years must be positive; rate must be non-negative."}), 400

    result = compute_emi(principal, annual_rate, years)
    return jsonify(result)


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# Vercel's Python runtime looks for a WSGI app named "app"
if __name__ == "__main__":
    app.run(debug=True)
