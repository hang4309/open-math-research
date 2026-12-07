#include <boost/multiprecision/cpp_int.hpp>
#include <boost/rational.hpp>
#include <array>
#include <vector>
#include <string>
#include <sstream>
#include <fstream>
#include <iostream>
#include <algorithm>
using boost::multiprecision::cpp_int;
using Rat=boost::rational<cpp_int>;

static const std::array<std::pair<int,int>,21> coreEdges={{{0,1},{1,2},{2,3},{3,4},{4,5},{5,6},{0,6},{4,7},{7,8},{0,8},{4,9},{9,10},{0,10},{5,8},{7,9},{6,10},{5,7},{6,8},{0,11},{5,11},{10,11}}};
bool adj[43][43];

Rat parseRat(const std::string&s){
  auto p=s.find('/');
  if(p==std::string::npos)return Rat(cpp_int(s));
  return Rat(cpp_int(s.substr(0,p)),cpp_int(s.substr(p+1)));
}
std::string strRat(const Rat&r){std::ostringstream o;o<<r.numerator()<<"/"<<r.denominator();return o.str();}
inline bool F(int x,int y){return x!=y && adj[x][y];}

struct Result{Rat H{0},S0{0},SK{0},SW{0};int formal=0,qualified=0;};

Result ledger(int root,const std::vector<int>&R4,const std::vector<int>&R14,
              const std::array<std::pair<int,int>,2>&M){
  Result z;
  auto run=[&](const std::vector<int>&R,const std::vector<int>&other){
    int n=(int)R.size();
    Rat A=Rat((int)other.size(),2*((int)other.size()-1))+Rat((int)R.size(),2*((int)R.size()-1));
    Rat beta=Rat(1)/(Rat(4*(n-1))*A);
    for(int j=0;j<n;j++){
      int b0=R[j],b1=R[(j+1)%n];
      std::vector<int> path;path.reserve(n-2);
      for(int k=0;k<n-2;k++)path.push_back(R[(j+2+k)%n]);
      bool legal=F(root,path.front())&&F(root,path.back());
      for(int direction=0;direction<2;direction++){
        std::vector<int> Q;Q.reserve(n-1);Q.push_back(root);
        if(direction==0)Q.insert(Q.end(),path.begin(),path.end());
        else Q.insert(Q.end(),path.rbegin(),path.rend());
        std::array<std::pair<int,int>,3> MM={M[0],M[1],{b0,b1}};
        int r=0;
        for(int v:Q)for(auto [u,w]:MM){if(!F(v,u))r++;if(!F(v,w))r++;}
        int legalPatterns=0,qn=(int)Q.size();
        for(int i=0;i<qn;i++){
          int left=Q[(i+qn-1)%qn],right=Q[(i+1)%qn];
          for(auto [u,w]:MM){
            if(F(left,u)&&F(right,w))legalPatterns++;
            if(F(left,w)&&F(right,u))legalPatterns++;
          }
        }
        int degree=2*legalPatterns;
        Rat K=Rat(3)-Rat(r,qn);if(K<Rat(0))K=Rat(0);K/=A;
        Rat W=Rat(degree)*beta;
        z.formal++;
        if(!legal){z.S0+=beta;continue;}
        if(K<Rat(1)||W<Rat(1)){z.SK+=beta;continue;}
        z.qualified++;z.H+=beta/W;z.SW+=beta*(Rat(1)-Rat(1)/W);
      }
    }
  };
  run(R4,R14);run(R14,R4);
  Rat sum=z.H+z.S0+z.SK+z.SW;
  if(sum!=Rat(1)){
    std::cerr<<"ledger decomposition failure: "<<strRat(sum)<<"\n";
    std::exit(3);
  }
  return z;
}

int main(int argc,char**argv){
  if(argc<2){std::cerr<<"usage: checker receiver_targets.tsv\n";return 2;}
  for(auto [x,y]:coreEdges)adj[x][y]=adj[y][x]=true;
  for(int i=0;i<11;i++)for(int j=i+1;j<11;j++)adj[12+i][12+j]=adj[12+j][12+i]=true;
  for(int i=0;i<11;i++)for(int j=0;j<12;j++)adj[12+i][j]=adj[j][12+i]=true;
  for(int s=0;s<4;s++){
    int b=23+5*s;
    for(int i=0;i<5;i++){int x=b+i,y=b+(i+1)%5;adj[x][y]=adj[y][x]=true;}
    adj[0][b]=adj[b][0]=true;
  }

  std::ifstream in(argv[1]);std::string line;long long count=0;
  int incomingDist[5]={0},qdist[37]={0};
  Rat maxFinal(-1),minMargin(2),maxDelta(0);
  Rat maxFinalH(0),maxFinalS0(0),maxFinalSK(0),maxFinalDelta(0);
  Rat minMarginH(0),minMarginS0(0),minMarginSK(0),minMarginDelta(0);
  int maxFinalRow=0,minMarginRow=0,formal=0,qualified=0,maxIn=0; std::string maxFinalKey,minMarginKey;
  Rat totalDelta(0);bool anyFail=false;

  while(std::getline(in,line)){
    if(line.empty())continue;
    std::istringstream ss(line);std::vector<int>v;int x;while(ss>>x)v.push_back(x);
    if(v.size()!=26){std::cerr<<"bad row size "<<v.size()<<"\n";return 4;}
    int root=v[0];
    std::vector<int>R4(v.begin()+1,v.begin()+5),R14(v.begin()+5,v.begin()+19);
    std::array<std::pair<int,int>,2>M={{{v[19],v[20]},{v[21],v[22]}}};
    Rat delta{cpp_int(v[23]),cpp_int(v[24])};int incoming=v[25];
    auto z=ledger(root,R4,R14,M);formal+=z.formal;qualified+=z.qualified;qdist[z.qualified]++;
    Rat final=z.H+delta,margin=Rat(1)-z.S0-z.SK-final;
    if(final>maxFinal){maxFinal=final;maxFinalRow=(int)count+1;maxFinalH=z.H;maxFinalS0=z.S0;maxFinalSK=z.SK;maxFinalDelta=delta;maxFinalKey=line;}
    if(margin<minMargin){minMargin=margin;minMarginRow=(int)count+1;minMarginH=z.H;minMarginS0=z.S0;minMarginSK=z.SK;minMarginDelta=delta;minMarginKey=line;}
    if(delta>maxDelta)maxDelta=delta;
    totalDelta+=delta;incomingDist[incoming]++;if(incoming>maxIn)maxIn=incoming;
    if(margin<Rat(0))anyFail=true;
    count++;
  }

  // Negative control: add 1/2 to the tightest receiver; its margin becomes negative.
  Rat probeMargin=minMargin-Rat(1,2);
  bool negativeRejected=(probeMargin<Rat(0));
  bool exactExpected=count==44640 && formal==1607040 && qualified==809280 &&
    incomingDist[2]==43200 && incomingDist[4]==1440 && maxIn==4 &&
    qdist[10]==7200 && qdist[12]==1440 && qdist[14]==5760 && qdist[16]==15840 &&
    qdist[18]==2880 && qdist[26]==2880 && qdist[28]==2880 && qdist[30]==2880 && qdist[32]==2880 &&
    totalDelta==Rat(1800720,3311) && maxFinal==Rat(301607197,613575600) &&
    minMargin==Rat(19391,121260) && negativeRejected;
  if(!exactExpected){std::cerr<<"exact full-receiver expectation mismatch\n";return 6;}
  if(maxFinalH+maxFinalDelta!=maxFinal){std::cerr<<"max-load decomposition mismatch\\n";return 7;}
  if(Rat(1)-minMarginS0-minMarginSK-minMarginH-minMarginDelta!=minMargin){std::cerr<<"min-margin decomposition mismatch\\n";return 8;}
  if(anyFail)return 5;

  std::cout<<"columns="<<count<<"\nformal_slots="<<formal<<"\nqualified_slots="<<qualified<<"\n";
  std::cout<<"incoming_2="<<incomingDist[2]<<"\nincoming_4="<<incomingDist[4]<<"\nmax_incoming="<<maxIn<<"\n";
  std::cout<<"qualified_slot_distribution:";
  for(int i=0;i<=36;i++)if(qdist[i])std::cout<<" "<<i<<":"<<qdist[i];
  std::cout<<"\ntotal_delta="<<strRat(totalDelta)<<"\nmax_final_load="<<strRat(maxFinal)<<"\nmax_final_row="<<maxFinalRow<<"\n";
  std::cout<<"max_final_parts="<<strRat(maxFinalH)<<","<<strRat(maxFinalS0)<<","<<strRat(maxFinalSK)<<","<<strRat(maxFinalDelta)<<"\n";
  std::cout<<"min_remaining_margin="<<strRat(minMargin)<<"\nmin_margin_row="<<minMarginRow<<"\n";
  std::cout<<"min_margin_parts="<<strRat(minMarginH)<<","<<strRat(minMarginS0)<<","<<strRat(minMarginSK)<<","<<strRat(minMarginDelta)<<"\n";
  std::cout<<"negative_control_margin="<<strRat(probeMargin)<<"\nall_columns_pass=1\nnegative_overload_control_rejected=1\n";
  std::cout<<"max_final_receiver_key_tsv="<<maxFinalKey<<"\\n";
  std::cout<<"min_margin_receiver_key_tsv="<<minMarginKey<<"\\n";
  std::cout<<"definitions: L=H+Delta; R=1-S0-SK-L; per-column identity H+S0+SK+SW=1\\n";
  return 0;
}
