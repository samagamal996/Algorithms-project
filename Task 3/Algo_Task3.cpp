#include <iostream>
#include <vector>
using namespace std;



void on(int k, vector<int>& toggles);


void off(int k, vector<int>& toggles) {
    if (k == 0) return;
    if (k == 1) {
        toggles.push_back(1);
        return;
    }
    off(k - 2, toggles);        // 1) prepare
    toggles.push_back(k);       // 2) toggle switch k
    on(k - 2, toggles);         // 3) restore
    off(k - 1, toggles);        // 4) continue with smaller problem
}


void on(int k, vector<int>& toggles) {
    if (k == 0) return;
    if (k == 1) {
        toggles.push_back(1);
        return;
    }
    on(k - 1, toggles);
    off(k - 2, toggles);
    toggles.push_back(k);
    on(k - 2, toggles);
}

vector<int> turnOffSwitches(int n) {
    vector<int> toggles;
    off(n, toggles);
    return toggles;
}

int main() {
    int n;
    cout << "Enter n: ";
    cin >> n;

    vector<int> toggles = turnOffSwitches(n);
    int minMoves = toggles.size();

    cout << "minMoves = " << minMoves << endl;
    cout << "toggles  = [";
    for (int i = 0; i < minMoves; i++) {
        cout << toggles[i];
        if (i + 1 < minMoves) cout << ", ";
    }
    cout << "]" << endl;
    return 0;
}
