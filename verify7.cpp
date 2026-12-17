// Independent classifier. Visit graphs one by one, extend colors recursively,
// and detect the five-cycle inside the neighborhood of a possible hub.
#include <cstdio>
#include <algorithm>
using namespace std;
unsigned nb[7];
int order7[7];
bool color(int depth,unsigned a,unsigned b,unsigned c) {
    if(depth==7) return true;
    int u=order7[depth];
    unsigned x=1u<<u;
    if(!(nb[u]&a) && color(depth+1,a|x,b,c))return true;
    if(a && !(nb[u]&b) && color(depth+1,a,b|x,c))return true;
    return b && !(nb[u]&c) && color(depth+1,a,b,c|x);
}
bool clique(){
    for(int a=0;a<7;a++) for(int b=a+1;b<7;b++) if(nb[a]&(1u<<b)){
        unsigned common=nb[a]&nb[b];
        for(int c=0;c<7;c++) if((common&(1u<<c)) && (nb[c]&common)) return true;
    }
    return false;
}
bool cycle(int at,int left,unsigned free_set,unsigned start){
    if(!left) return nb[at]&start;
    for(int i=0;i<7;i++) if((free_set & nb[at])&(1u<<i))
        if(cycle(i,left-1,free_set^(1u<<i),start)) return true;
    return false;
}
bool wheel(){
    for(int h=0;h<7;h++) for(int v=0;v<7;v++) if(nb[h]&(1u<<v))
        if(cycle(v,4,nb[h]^(1u<<v),1u<<v)) return true;
    return false;
}
int main(int argc,char** argv){
    int co=0,k=0,w=0,other=0;
    for(unsigned g=0;g<(1u<<21);g++){
        fill(nb,nb+7,0u);
        unsigned bit=1;
        for(int i=0;i<7;i++){
            order7[i]=i;
            for(int j=i+1;j<7;j++,bit<<=1)if(g&bit){nb[i]|=1u<<j; nb[j]|=1u<<i;}
        }
        if(clique()){k++;continue;}
        sort(order7,order7+7,[](int i,int j){return __builtin_popcount(nb[i])>__builtin_popcount(nb[j]);});
        if(color(0,0,0,0))co++;
        else if(wheel())w++;
        else {
            other++;
            if(argc>1){
                int failing=0;
                for(int a=0;a<7;a++)for(int b=a+1;b<7;b++)if(nb[a]&(1u<<b)){
                    nb[a]^=1u<<b; nb[b]^=1u<<a;
                    if(!color(0,0,0,0)) failing++;
                    nb[a]^=1u<<b; nb[b]^=1u<<a;
                }
                printf("%u %d\n",g,failing);
            }
        }
    }
    printf("%d %d %d %d\n",co,k,w,other);
    return 0;
}
