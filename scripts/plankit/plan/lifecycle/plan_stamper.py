"""PlanStamper: set the status, bump the version, date it, and log the change in the Revision log."""
import datetime


class PlanStamper(object):
    @staticmethod
    def stamp(doc, status, note=None, bump=True):
        """-> the new version. The first stamp of a plan without a version is v1 whatever 'bump' says."""
        version = int(doc.front.get("version") or 0)
        version = version + 1 if bump or not version else version
        today = datetime.date.today().isoformat()
        doc.set_front(status=status, version=version, updated=today,
                      approved=today if status == "approved" else doc.front.get("approved", ""))
        if note:
            doc.append_log(version, note)
        doc.save()
        return version
