import { Component } from "react";
import { Link } from "react-router-dom";
import { Empty } from "@/components/kit";
export function DataUnavailable({retry,home=false,title="Unable to load data"}){
  return <div role="alert" data-testid="data-unavailable"><Empty title={title} action={<div className="flex flex-wrap gap-2 mt-2"><button type="button" className="btn btn--sm" onClick={retry || (()=>window.location.reload())}>Try again</button>{home&&<Link to="/" className="btn btn--ghost btn--sm">Home</Link>}</div>}>Check your connection or try again. A failed request does not mean that this content is missing.</Empty></div>;
}
export class RouteRecovery extends Component {
  state={failed:false};
  static getDerivedStateFromError(){return {failed:true};}
  render(){
    if(this.state.failed)return <div className="wrap page-head pb-24"><DataUnavailable home retry={()=>window.location.reload()} title="Unable to open this page" /></div>;
    return this.props.children;
  }
}
