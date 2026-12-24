// FocDrive two-surface escape and signal router. Distances in tenths of a mm.
// The caller defines the power planes, keepouts, copper obstacles and pin
// pairs.
#include <algorithm>
#include <cmath>
#include <iostream>
#include <map>
#include <queue>
#include <stdexcept>
#include <string>
#include <tuple>
#include <vector>
using namespace std;
constexpr int W = 2250, H = 1650, N = W * H;
struct Cell {
  // Closest two foreign-net candidates allow reuse of same-net copper.
  float d = 20, e = 20;
  int n = -1, m = -1;
  void add(int id, float r) {
    if (id == n) {
      d = min(d, r);
      return;
    }
    if (r < d) {
      e = d;
      m = n;
      d = r;
      n = id;
    } else if (r < e) {
      e = r;
      m = id;
    }
  }
  float gap(int id) const { return id == n ? e : d; }
};
// Wide routes must clear every object. Ordinary routes need extra
// spacing only to wide objects. Both checks ignore same-net copper.
vector<Cell> cells(2 * N), wide(2 * N);
vector<bool> hv(1024);
float gapAt(int p, int id) {
  return hv.at(id) ? wide[p].gap(id) : cells[p].gap(id);
}
vector<bool> nodrill(N);
vector<int> cost(2 * N, 1000000000), prevstep(2 * N);
map<string, int> nets;
int X(int p) { return p % W; }
int Y(int p) { return (p % N) / W; }
int Z(int p) { return p / N; }
int pt(double x, double y, int layer) {
  if (!(x >= 10 && x <= 220 && y >= 10 && y <= 160 &&
        (layer == 0 || layer == 1)))
    throw std::out_of_range("outside FocDrive grid");
  return lround(x * 10 - .5) + W * lround(y * 10 - .5) + layer * N;
}

void box(int net, int layer, double x, double y, double w, double h,
         double radius, bool pad) {
  x = x * 10 - .5;
  y = y * 10 - .5;
  w *= 5;
  h *= 5;
  radius *= 10;
  for (int j = int(y - h - radius - 10); j <= y + h + radius + 10; j++)
    for (int i = int(x - w - radius - 10); i <= x + w + radius + 10; i++) {
      double a = max(0., abs(i - x) - w), b = max(0., abs(j - y) - h);
      float r = sqrt(a * a + b * b) - radius;
      if (i < 0 || i >= W || j < 0 || j >= H)
        continue;
      int p = j * W + i;
      if (layer != 1) {
        wide[p].add(net, r - 4);
        cells[p].add(net, hv.at(net) ? r - 4 : r);
      }
      if (layer != 0) {
        wide[p + N].add(net, r - 4);
        cells[p + N].add(net, hv.at(net) ? r - 4 : r);
      }
      if (pad && r < 3.6)
        nodrill[p] = true;
    }
}

bool via(int p, int id) {
  p %= N;
  return !nodrill[p] && gapAt(p, id) >= 5.2 && gapAt(p + N, id) >= 5.2;
}
int dist(int p, int q) {
  int a = abs(X(p) - X(q)), b = abs(Y(p) - Y(q));
  return 10 * max(a, b) + 4 * min(a, b);
}
using Step = tuple<int, int, int>;
bool route(string net, int id, int start, int end, double width, bool plane,
           int minx, int miny, int maxx, int maxy) {
  vector<int> touched;
  priority_queue<Step, vector<Step>, greater<Step>> todo;
  auto push = [&](int p, int value, int step) {
    if (cost[p] <= value)
      return;
    touched.push_back(p);
    cost[p] = value;
    prevstep[p] = step;
    int estimate =
        plane ? 0 : dist(p, end) * 15 / 10 + (Z(p) != Z(end) ? 300 : 0);
    todo.emplace(value + estimate, value, p);
  };
  float clearance = 2.06 + width * 5;
  if (gapAt(start, id) < clearance || (!plane && gapAt(end, id) < clearance))
    return false;
  push(start, 0, 0);
  bool found = false;
  const int delta[] = {1, -1, W, -W, 1 + W, -1 - W, 1 - W, -1 + W};
  while (!todo.empty() && touched.size() < 1800000) {
    auto [score, g, p] = todo.top();
    todo.pop();
    if (cost[p] != g)
      continue;
    if (plane ? (X(p) >= minx && Y(p) >= miny && X(p) <= maxx && Y(p) <= maxy &&
                 via(p, id))
              : p == end) {
      found = true;
      end = p;
      break;
    }
    for (int i = 0; i < 8; i++) {
      int q = p + delta[i];
      if (X(q) < 110 || Y(q) < 110 || X(q) > 2190 || Y(q) > 1590)
        continue;
      float gap = gapAt(q, id);
      if (gap < clearance)
        continue;
      int bend = prevstep[p] && prevstep[p] != delta[i] ? 34 : 0;
      int penalty = gap < clearance + 1 ? 3 : 0;
      push(q, g + (i >= 4 ? 14 : 10) + bend + penalty, delta[i]);
    }
    if (!plane && via(p, id)) {
      int jump = Z(p) ? -N : N;
      push(p + jump, g + 410, jump);
    }
  }
  if (found) {
    auto drill = [&](int p) {
      cout << "via " << net << " " << X(p) << " " << Y(p) << "\n";
      box(id, 2, X(p) * .1 + .05, Y(p) * .1 + .05, 0, 0, .3, true);
    };
    if (plane)
      drill(end);
    for (int p = end; p != start;) {
      int step = prevstep[p];
      if (abs(step) == N) {
        drill(p);
        p -= step;
        continue;
      }
      int to = p;
      while (p != start && prevstep[p] == step) {
        box(id, Z(p), X(p) * .1 + .05, Y(p) * .1 + .05, 0, 0, width / 2, false);
        p -= step;
      }
      box(id, Z(p), X(p) * .1 + .05, Y(p) * .1 + .05, 0, 0, width / 2, false);
      cout << "track " << net << " " << Z(p) << " " << X(p) << " " << Y(p)
           << " " << X(to) << " " << Y(to) << " " << width << "\n";
    }
  }
  for (int t : touched)
    cost[t] = 1000000000;
  return found;
}
int main() {
  string op, net;
  bool failed = false;
  while (cin >> op >> net) {
    if (!nets.count(net))
      nets[net] = nets.size() + 1;
    int id = nets[net], l, k;
    if (op == "hv") {
      hv.at(id) = true;
      continue;
    }
    double x, y, w, h, r;
    cin >> l >> x >> y;
    if (op == "pad" || op == "copper") {
      cin >> w >> h >> r;
      box(id, l, x, y, w, h, r, op == "pad");
    } else {
      double xx, yy, tx, ty;
      cin >> k >> xx >> yy >> w >> tx >> ty;
      bool ok = false;
      for (double size : {w, 0.2}) {
        if (size > w)
          continue;
        if (route(net, id, pt(x, y, l), pt(xx, yy, k), size, op == "plane",
                  int(xx * 10), int(yy * 10), int(tx * 10), int(ty * 10))) {
          ok = true;
          break;
        }
        if (size == 0.2)
          break;
      }
      if (!ok) {
        failed = true;
        cerr << "failed " << op << " " << net << " " << x << " " << y << " to "
             << xx << " " << yy << "\n";
      }
    }
  }
  return failed ? 1 : 0;
}
