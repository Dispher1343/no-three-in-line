// Independent integer check: modular slope buckets with exact determinants on collisions.
#include <vector>
#include <iostream>
#include <utility>
#include <set>
#include <stdexcept>
using namespace std;
constexpr int P=65537;
int main(){
 vector<int> inv(P);inv[1]=1;for(int i=2;i<P;i++)inv[i]=P-(long long)(P/i)*inv[P%i]%P;
 int n,k;
 while(cin>>n>>k){
  if(n>=P)throw runtime_error("size");
  vector<int>x(k),y(k),bucket(P+1,-1),tag(P+1,-1),next(k);
  set<pair<int,int>> pts;
  for(int i=0;i<k;i++)if(!(cin>>x[i]>>y[i])||unsigned(x[i])>=n||unsigned(y[i])>=n||!pts.emplace(x[i],y[i]).second)throw runtime_error("bad input");
  for(int i=0;i<k;i++)for(int j=i+1;j<k;j++){
    int a=x[j]-x[i],b=y[j]-y[i];int key=a?((long long)(b+P)*inv[(a+P)%P])%P:P;
    if(tag[key]!=i){tag[key]=i;bucket[key]=-1;}
    for(int t=bucket[key];t>=0;t=next[t])if((long long)a*(y[t]-y[i])==(long long)b*(x[t]-x[i]))throw runtime_error("collinear");
    next[j]=bucket[key];bucket[key]=j;
  }
  cout<<n<<" "<<k<<" verified "<<(long long)k*(k-1)/2<<" pairs"<<endl;
 }
}
