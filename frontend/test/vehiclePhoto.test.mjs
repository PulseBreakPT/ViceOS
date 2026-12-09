import test from "node:test";
import assert from "node:assert/strict";
import { reviewedPhotoWidget } from "../src/lib/vehiclePhoto.mjs";
const entity={category:"vehicles",slug:"ascot-paragon",spoiler:false};
const url="https://gtatown.com/embed/w/vehicle/ascot-paragon";
const record={key:"vehicles",slug:entity.slug,sources:[{name:"Vehicle photo on GTA Town",url}]};
test("uses the previously reviewed, exact provider widget URL",()=>assert.equal(reviewedPhotoWidget(entity,record),url));
test("no widget overrides official media, an undisclosed vehicle or one without a review",()=>{
 for(const patch of [{spoiler:true},{masked:true},{image:"publisher-photo"},{slug:"wrong-variant"},{slug:"../../something"}])assert.equal(reviewedPhotoWidget({...entity,...patch},record),null);
 assert.equal(reviewedPhotoWidget(entity,{...record,gallery:[{}]}),null);
 assert.equal(reviewedPhotoWidget(entity,null),null);
 assert.equal(reviewedPhotoWidget(entity,{...record,sources:[{name:"Vehicle photo on GTA Town",url:url+"?next=x"}]}),null);
});
