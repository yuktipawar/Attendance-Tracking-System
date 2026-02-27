import time

class ActivityMonitor:
    def __init__(self):
        self.last_seen = time.time()

    def update(self, detected):
        if detected:
            self.last_seen = time.time()
            return "Active"

        if time.time() - self.last_seen > 10:
            return "Inactive"

        return "Active"
