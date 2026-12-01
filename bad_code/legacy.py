"""Намеренно плохой код (исходник для рефакторинга): сводка по вакансиям для отчёта HR."""
def proc(d, s=None):
    # плохо: магические числа, вложенные if, дублирование, имена a/b/m/g/c, три результата в кортеже
    r = []
    t = 0
    c = {}
    for x in d:
        a = x["salary_min"]
        b = x["salary_max"]
        if x["status"] == "open":
            if a > 0 and b > 0:
                if a > b:
                    a, b = b, a
                m = (a + b) / 2
                if x.get("remote") == True:  # noqa: E712 — плохой код оставлен как есть
                    m = m * 0.9
                if m > 300000:
                    g = "senior"
                    r.append({"id": x["id"], "grade": "senior", "tax": round(m * 0.13, 2),
                              "net": round(m - m * 0.13, 2)})
                elif m > 150000:
                    g = "middle"
                    r.append({"id": x["id"], "grade": "middle", "tax": round(m * 0.13, 2),
                              "net": round(m - m * 0.13, 2)})
                else:
                    g = "junior"
                    r.append({"id": x["id"], "grade": "junior", "tax": round(m * 0.13, 2),
                              "net": round(m - m * 0.13, 2)})
                t = t + m
                if g in c:
                    c[g] = c[g] + 1
                else:
                    c[g] = 1
            else:
                r.append({"id": x["id"], "grade": "unknown", "tax": 0, "net": 0})
                if "unknown" in c:
                    c["unknown"] = c["unknown"] + 1
                else:
                    c["unknown"] = 1
        else:
            pass
    if s == "tax":
        r.sort(key=lambda z: z["tax"], reverse=True)
    elif s == "id":
        r.sort(key=lambda z: z["id"])
    return r, round(t, 2), c
