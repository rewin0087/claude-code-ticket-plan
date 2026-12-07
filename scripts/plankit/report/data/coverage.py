"""Coverage: how much of the plan's requirements the implementation covers, as a percent.

done = 100, partial = its percent, not_done = 0; not_applicable requirements are left out.
"""


class Coverage(object):
    @staticmethod
    def of(requirements):
        counted = [r for r in requirements if r.get("status") != "not_applicable"]
        counts = {}
        for r in requirements:
            counts[r.get("status")] = counts.get(r.get("status"), 0) + 1
        percent = round(sum(r.get("percent", 0) for r in counted) / float(len(counted))) if counted else 100
        return {"percent": int(percent), "counted": len(counted), "counts": counts,
                "complete": bool(counted) and all(r.get("status") == "done" for r in counted)}
