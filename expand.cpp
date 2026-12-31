// One deterministic greedy extension per direct board. Compile with C++17.
#include <algorithm>
#include <iostream>
#include <vector>
#include <numeric>
#include <fstream>
#include <string>
#include <stdexcept>
using namespace std;
struct P{int x,y;};
int main(){
 int n,d,k;
 while(cin>>n>>d>>k){
  const int m=n+2*d;
  vector<unsigned char> mask(m*m);vector<P> a(k);
  for(P &p:a){cin>>p.x>>p.y;p.x+=d;p.y+=d;mask[p.y*m+p.x]=2;}
  auto line=[&](P u,P v){int dx=v.x-u.x,dy=v.y-u.y,g=gcd(dx,dy);dx/=g;dy/=g;
   for(int s:{1,-1}){
    for(int x=u.x+s*dx,y=u.y+s*dy;unsigned(x)<m && unsigned(y)<m;x+=s*dx,y+=s*dy){
     if(x==v.x && y==v.y)continue;
     auto &z=mask[y*m+x]; if(z==2)throw runtime_error("collinear in source");z=1;
    }
   }
  };
  for(int i=0;i<k;i++)for(int j=0;j<i;j++)line(a[i],a[j]);
  int x0=d,x1=d+n-1,y0=d,y1=d+n-1;
  vector<P> free;for(int y=0;y<m;y++)for(int x=0;x<m;x++)if(mask[y*m+x]==0)free.push_back({x,y});
  auto side=[&](P p){return 1+max(max(x1,p.x)-min(x0,p.x),max(y1,p.y)-min(y0,p.y));};
  ofstream out("extra-"+to_string(n)+".txt");
  while(1){P q;int best=n+d+1;
   for(auto p:free)if(!mask[p.y*m+p.x] && side(p)<best){q=p;best=side(q);}
   if(best>n+d)break;
   x0=min(x0,q.x);y0=min(y0,q.y);x1=max(x1,q.x);y1=max(y1,q.y);
   for(auto p:a)line(q,p);
   mask[q.y*m+q.x]=2;a.push_back(q);out<<best<<' '<<q.x-d<<' '<<q.y-d<<'\n';
  }
  cout<<n<<" tested to "<<n+d<<", free "<<free.size()<<", added "<<a.size()-k<<endl;
 }
}
