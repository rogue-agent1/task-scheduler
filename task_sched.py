import argparse, collections, heapq

class Task:
    def __init__(self, name, priority=0, duration=1, deps=None):
        self.name = name; self.priority = priority
        self.duration = duration; self.deps = deps or []
        self.status = "pending"
    def __lt__(self, other): return self.priority > other.priority

class Scheduler:
    def __init__(self):
        self.tasks = {}
        self.completed = []
    def add(self, task):
        self.tasks[task.name] = task
    def ready(self):
        return [t for t in self.tasks.values()
                if t.status == "pending" and
                all(self.tasks[d].status == "done" for d in t.deps if d in self.tasks)]
    def run(self):
        time = 0
        timeline = []
        while any(t.status != "done" for t in self.tasks.values()):
            ready = self.ready()
            if not ready:
                pending = [t.name for t in self.tasks.values() if t.status != "done"]
                timeline.append((time, "DEADLOCK", pending))
                break
            ready.sort()
            task = ready[0]
            task.status = "running"
            timeline.append((time, "start", task.name))
            time += task.duration
            task.status = "done"
            self.completed.append(task.name)
            timeline.append((time, "done", task.name))
        return timeline

def main():
    p = argparse.ArgumentParser(description="Task scheduler")
    p.add_argument("--demo", action="store_true")
    args = p.parse_args()
    if args.demo:
        s = Scheduler()
        s.add(Task("compile", priority=3, duration=5))
        s.add(Task("test", priority=2, duration=3, deps=["compile"]))
        s.add(Task("lint", priority=1, duration=2))
        s.add(Task("docs", priority=0, duration=2, deps=["compile"]))
        s.add(Task("deploy", priority=4, duration=1, deps=["test", "lint"]))
        s.add(Task("notify", priority=0, duration=1, deps=["deploy"]))
        timeline = s.run()
        print("Timeline:")
        for time, action, name in timeline:
            icon = "▶️" if action == "start" else "✅" if action == "done" else "🔒"
            print(f"  t={time:3d} {icon} {action:>5s} {name}")
        print(f"\nOrder: {' → '.join(s.completed)}")
    else: p.print_help()

if __name__ == "__main__":
    main()
