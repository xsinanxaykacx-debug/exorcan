async function request(path){
 const response=await fetch(path,{headers:{Accept:"application/json"},cache:"no-store"});
 if(!response.ok) throw new Error(`HTTP ${response.status} ${response.statusText}`);
 return response.json();
}
export const getHealth=()=>request("/api/health");
export const getOverview=()=>request("/api/overview");
export const getMatches=()=>request("/api/matches");
export const getMovements=()=>request("/api/analysis/movements");
