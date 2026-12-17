// Check every labeled graph directly without the Python relabeling table.
// Counts are integral. Probabilities in this additional check use long double.
#define main original_verifier
#include "verify7.cpp"
#undef main
#include <array>
#include <cmath>
#include <vector>
struct Record {
    std::array<long double,4> prob{};
    std::array<unsigned long long,4> paths{};
    unsigned long long total=0;
};
int main(){
    std::vector<int> pos(1<<21,-1);
    std::vector<Record> states;
    states.reserve(650000);
    int mismatch=0;
    long double minimum=1;
    for(unsigned m=0;m<(1<<21);m++){
        fill(nb,nb+7,0u);
        unsigned bit=1;
        for(int i=0;i<7;i++){
            order7[i]=i;
            for(int j=i+1;j<7;j++,bit<<=1)if(m&bit){nb[i]|=1u<<j;nb[j]|=1u<<i;}
        }
        if(color(0,0,0,0))continue;
        Record x;
        int n=0;
        for(unsigned k=m;k;k&=k-1){
            int p=pos[m^(k&-k)];
            if(p<0)continue;
            auto &child=states[p];
            n++;
            x.total+=child.total;
            for(int i=0;i<4;i++){
                x.paths[i]+=child.paths[i];
                x.prob[i]+=child.prob[i];
            }
        }
        if(n==0){
            int k=__builtin_popcount(m);
            int slot=k==6?0:k==10?1:k==11?2:k==12?3:-1;
            if(slot<0)return 2;
            x.total=x.paths[slot]=1;
            x.prob[slot]=1;
        } else for(auto &v:x.prob)v/=n;
        long double gap=0;
        for(int j=0;j<4;j++)gap=max(gap,fabsl(x.prob[j]-(long double)x.paths[j]/x.total));
        if(gap>1e-12L){mismatch++;minimum=min(minimum,gap);}
        pos[m]=states.size();
        states.push_back(x);
    }
    printf("%zu %d %.12Lf\n",states.size(),mismatch,minimum);
}
