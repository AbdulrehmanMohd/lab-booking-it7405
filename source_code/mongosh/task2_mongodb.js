// 2.1 Database and collections
use("lab_booking_db");
show collections;
db.bookings_resource.findOne();
db.bookings_booking.findOne();           // resource_id is an ObjectId, contact is embedded
db.bookings_booking.find().sort({ _id: -1 }).limit(1);

// 2.2 CREATE - scratch collection crud_demo
db.crud_demo.insertOne({ name: "Logic Analyzer", category: "Electronics", location: "Lab 2", quantity: 2, is_available: true, created_at: new Date() });
db.crud_demo.insertMany([
  { name: "Function Generator", category: "Electronics", location: "Lab 2", quantity: 4, is_available: true,  created_at: new Date() },
  { name: "Laser Cutter",       category: "Fabrication", location: "Workshop 1", quantity: 1, is_available: false, created_at: new Date() },
  { name: "VR Headset",         category: "Computing",   location: "Lab 1", quantity: 5, is_available: true,  created_at: new Date() }
]);

// 2.3 READ
db.crud_demo.find({ category: "Electronics" });
db.crud_demo.find({ category: "Electronics" }, { name: 1, location: 1, _id: 0 });
db.crud_demo.find({ quantity: { $gte: 3 } }).sort({ quantity: -1 });
db.bookings_booking.findOne({ "contact.name": "Abdul" });   // use any contact name from your data

// 2.4 UPDATE
db.crud_demo.updateOne({ name: "Logic Analyzer" }, { $set: { quantity: 6 } });
db.crud_demo.updateMany({ category: "Electronics" }, { $set: { location: "Lab 5" } });
db.crud_demo.replaceOne({ name: "VR Headset" }, { name: "VR Headset Pro", category: "Computing", location: "Lab 1", quantity: 8, is_available: true, created_at: new Date() });
db.crud_demo.find();

// 2.5 DELETE
db.crud_demo.deleteOne({ name: "Laser Cutter" });
db.crud_demo.deleteMany({ category: "Electronics" });
db.crud_demo.find();
db.crud_demo.drop();

// 2.6 INDEXES
db.bookings_booking.countDocuments();
db.bookings_booking.getIndexes();   // _id, user_id, resource_id (Django FK indexes) and resource_date_idx

// helper: print the key parts of explain("executionStats")
function summ(cursor) {
  const e = cursor.explain("executionStats");
  printjson(e.queryPlanner.winningPlan);
  printjson({
    nReturned: e.executionStats.nReturned,
    totalKeysExamined: e.executionStats.totalKeysExamined,
    totalDocsExamined: e.executionStats.totalDocsExamined,
    executionTimeMillis: e.executionStats.executionTimeMillis
  });
}

// 2.7 QUERY 1: clash check (resource + date)
const sample = db.bookings_booking.findOne();
const rid = sample.resource_id;
const day = sample.date;

// A: no usable index (forced collection scan)
summ(db.bookings_booking.find({ resource_id: rid, date: day }).hint({ $natural: 1 }));

// B: only Django's single-field resource_id index
db.bookings_booking.dropIndex("resource_date_idx");
summ(db.bookings_booking.find({ resource_id: rid, date: day }));

// C: compound index (recreate it with the same name Django uses)
db.bookings_booking.createIndex({ resource_id: 1, date: 1 }, { name: "resource_date_idx" });
summ(db.bookings_booking.find({ resource_id: rid, date: day }));

// 2.8 QUERY 2: pending requests sorted by date
summ(db.bookings_booking.find({ status: "pending" }).sort({ date: 1 }));                 // Figure 9 (SORT over COLLSCAN)
db.bookings_booking.createIndex({ status: 1, date: 1 }, { name: "status_date_idx" });
summ(db.bookings_booking.find({ status: "pending" }).sort({ date: 1 }));                 // Figure 10 (IXSCAN, no SORT)
db.bookings_booking.getIndexes();
