export async function api<T=any>(path:string,init?:RequestInit):Promise<T>{const r=await fetch(path,init);if(!r.ok)throw new Error(`${r.status} ${await r.text()}`);return r.json()}
export const post=(path:string,data:unknown={})=>api(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
