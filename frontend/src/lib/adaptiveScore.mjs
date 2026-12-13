export const weights=Object.freeze({organization:15,hierarchy:15,navigation:15,responsiveness:15,performance:10,accessibility:10,consistency:10,integrity:10});
export function tier(score){return score>=98?"SSS":score>=95?"SS":score>=90?"S":score>=80?"A":score>=70?"B":"C";}
// Unknown dimensions are never silently counted as passed.
export function scoreAdaptive(metrics={}){
  let earned=0,coverage=0;const dimensions={};
  for(const [key,weight] of Object.entries(weights)){
    const value=metrics[key];
    const valid=typeof value==="number"&&Number.isFinite(value)&&value>=0&&value<=1;
    dimensions[key]={weight,value:valid?value:null};
    if(valid){coverage+=weight;earned+=value*weight;}
  }
  const score=coverage?Math.round(100*earned/coverage):null;
  return {score,coverage,tier:coverage===100?tier(score):null,provisional:coverage!==100,dimensions};
}
export function observedMetrics({headingCount,hasOverflow,nestedCards,hasError,unreadable,hasRouteLink,format,duplicateIds}){
  return {
    organization:Number(nestedCards===0),
    hierarchy:Number(headingCount===1),
    navigation:hasRouteLink===true?1:null,
    responsiveness:Number(!hasOverflow),
    performance:null,
    accessibility:unreadable||duplicateIds?0:null,
    consistency:typeof format==="string"&&format?1:null,
    integrity:hasError?0:null
  };
}
