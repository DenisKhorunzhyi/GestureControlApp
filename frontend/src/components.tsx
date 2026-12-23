import type{ReactNode}from'react';
export function PageHead({eyebrow,title,children,actions}:{eyebrow:string,title:string,children?:ReactNode,actions?:ReactNode}){return <header className="pagehead"><div><div className="eyebrow">{eyebrow}</div><h1>{title}</h1>{children&&<p>{children}</p>}</div>{actions&&<div className="headActions">{actions}</div>}</header>}
export function Metric({label,value,note}:{label:string,value:ReactNode,note?:string}){return <div className="metric"><span>{label}</span><strong>{value}</strong>{note&&<small>{note}</small>}</div>}
export function Panel({title,kicker,children,className=''}:{title?:string,kicker?:string,children:ReactNode,className?:string}){return <section className={`panel ${className}`}>{(title||kicker)&&<div className="panelHead"><div>{kicker&&<span>{kicker}</span>}{title&&<h3>{title}</h3>}</div></div>}{children}</section>}
export function Empty({children}:{children:ReactNode}){return <div className="empty">{children}</div>}
