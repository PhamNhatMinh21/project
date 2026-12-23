// kb_diabetes02.cypher | Neo4j 5+ | UTF-8

CALL {
UNWIND [
  {id: "dbc991c30044a6930273df5d1dc47689", name: "Hôn mê tăng áp lực thẩm thấu"},
  {id: "25ab639875e76660b7646886de175f3b", name: "Tổn thương thần kinh"},
  {id: "320dee6e6457acfc3fec68117e9b6bea", name: "Tăng huyết áp"}
] AS row
MERGE (n:Complication {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "902cc068d717116c36d8e28339c9b0a7", name: "Đường huyết lúc đói"},
  {id: "3e79c3dbb36f8339e92c49a418d36f8a", name: "HbA1c"},
  {id: "80c0d6d1be188a805b7ab35cfb698092", name: "Khám đáy mắt"}
] AS row
MERGE (n:DiagnosticTest {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "24a72f792b462e70385dea8c94d65919", name: "Đái tháo đường tuýp 2"},
  {id: "16c8ec6c83295ad0d3d43135c3afaa05", name: "Đái tháo đường"},
  {id: "aea356d6ad39e48113cc6f34c4404d73", name: "Bệnh võng mạc đái tháo đường"}
] AS row
MERGE (n:Disease {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "3ff155bbd04be6f67efe708df5f96a8f", name: "Thừa cân, béo phì"},
  {id: "39ff0393efd8431aa8ce27c36bc3b904", name: "Ít vận động"},
  {id: "433ec74aeb5635557aa1d6b52322eb30", name: "Tiền sử gia đình"}
] AS row
MERGE (n:RiskFactor {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "aac2f835c0cb72b2b1befcf8f03a52a3", name: "Ăn nhiều"},
  {id: "bd88de38ebd51cc4778a29a931ab2dea", name: "Khát nhiều"},
  {id: "ad068ef0088e7426e2c31f714b7e442f", name: "Tiểu nhiều"},
  {id: "f9829f06a205addea2be5be0862e6ec8", name: "Sụt cân"}
] AS row
MERGE (n:Symptom {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "17c521a57793c2963b558c9e2cdc6733", name: "Chế độ dinh dưỡng"},
  {id: "602d425cb8e033b4c75cd8e1c52e5fff", name: "Vận động thể lực"},
  {id: "a36cd83d61ee5659ace0c3aa3fc8f368", name: "Insulin"},
  {id: "0febfefa9ff6ff5ae59aab7464f60c7a", name: "Thuốc hạ đường huyết"},
  {id: "f7b56f9a4e0deb09e6058898022c7d60", name: "Metformin"},
  {id: "506bbfe0792e40c5603aa119c00c23b4", name: "Thuốc ức chế men chuyển"}
] AS row
MERGE (n:Treatment {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "7a5b331a06de775046ce1d6b61fe1335", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "dbc991c30044a6930273df5d1dc47689", evidence_ids: ["849cb5ac2120f56ad54e458441d795a1"], evidence_texts: ["Hôn mê tăng áp lực thẩm thấu: là biến chứng cấp tính, thường găp ở tiểu đường tuýp 2 (tuýp 1 hay gặp nhiễm toan ceton)."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng cấp tính"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "47fb1aefe6d4fb581e77e6385be773be", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "aea356d6ad39e48113cc6f34c4404d73", evidence_ids: ["705241369ee252e22468fbe9f1862739"], evidence_texts: ["Nhìn mờ (do biến chứng võng mạc, đục thủy tinh thể)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng mạn tính"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "cfc51e06cf1815ad34c0a5e9397cb31c", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "25ab639875e76660b7646886de175f3b", evidence_ids: ["1c54d10d3ea399dbb85c3d746a0c983b", "38ee361276fcd95c29c12b5b95d50670"], evidence_texts: ["Tê bì dị cảm ở bàn chân (biến chứng thần kinh)", "Đầy bụng, chậm tiêu, nuốt khó (biến chứng thần kinh tự động gây liệt dạ dày, thực quản)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng mạn tính", "Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng mạn tính"], evidence_populations: ["general", "general"], evidence_uncertain: [false, false], evidence_conditional: [false, false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:CO_BIEN_CHUNG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "c69fdad77119f34077a81110083c6f61", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "aac2f835c0cb72b2b1befcf8f03a52a3", evidence_ids: ["450822a68b140b90ce43d8847b7788e7"], evidence_texts: ["Ăn nhiều"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "b36e69edfebaa97186ba02370cdc7a4a", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "bd88de38ebd51cc4778a29a931ab2dea", evidence_ids: ["09ebbe9ec33fbe57c502d76f55243f6c"], evidence_texts: ["Uống nhiều (hay khát nước)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "70563ca607fee09739c81f48e7c25067", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "ad068ef0088e7426e2c31f714b7e442f", evidence_ids: ["f0bb78b9e1ad76920c66a40f263ad46d"], evidence_texts: ["Tiểu nhiều (do đường trong nước tiểu cao, gây lợi niệu thẩm thấu)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "05b0f4922af4c8c5046005771eec358e", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "f9829f06a205addea2be5be0862e6ec8", evidence_ids: ["9518a8f1c666bbfea1eb9a7e40a2dc8a"], evidence_texts: ["Gầy nhiều (gầy sút cân): bệnh nhân tiểu đường tuýp 2 thường có thể trạng béo, nhưng khi có triệu chứng tăng đường huyết không kiểm soát, hoặc tiểu đường mới phát hiện, họ có thể có giai đoạn sụt cân không rõ lí do, ngoài ý muốn."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [true], evidence_conditional: [true]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:CO_TRIEU_CHUNG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "b117fe46aa3aa54d95010f6c2f10c058", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "3ff155bbd04be6f67efe708df5f96a8f", evidence_ids: ["7ea83b996e8bde237c34fd48d7574d30"], evidence_texts: ["Béo phì: tình trạng thừa cân làm tăng sự đề kháng insulin"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Đối tượng nguy cơ bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "11eebd836a06fc6fed7d90eddd661853", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "39ff0393efd8431aa8ce27c36bc3b904", evidence_ids: ["2a20d58e49a5e84ac005a77aa86b912a"], evidence_texts: ["Lối sống tĩnh tại: ít vận động,"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Đối tượng nguy cơ bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "b25d59fcd23506ef70b2cb7cd544c49b", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "433ec74aeb5635557aa1d6b52322eb30", evidence_ids: ["0fa501889e6c4cfb59ee81954dd74ada"], evidence_texts: ["Tiền sử gia đình có người tiểu đường tuýp 2"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Đối tượng nguy cơ bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "227113967df9750aae22aa35b0ad74f6", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "320dee6e6457acfc3fec68117e9b6bea", evidence_ids: ["e095fd3b3aa200004029128799e02792"], evidence_texts: ["Tăng huyết áp"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Đối tượng nguy cơ bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:CO_YEU_TO_NGUY_CO]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "9ba746bcd306f266cff1ac12fbe669b1", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "a36cd83d61ee5659ace0c3aa3fc8f368", evidence_ids: ["153370ea4ee01c778e8def82434fe641", "4a9cca4f80254efba2593817744f3b41"], evidence_texts: ["Kiểm soát đường huyết: có thể dùng thuốc viên hoặc tiêm insulin tùy mức độ đường huyết và giai đoạn bệnh.", "Hiện nay có nhiều loại thuốc mới đem lại hiệu quả tốt: empagliflozin, dapagliflozin… Khi cần dùng insulin thì phải dùng theo phác đồ, tuân thủ giờ tiêm và liều lượng tránh bị tụt đường huyết."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Các biện pháp điều trị bệnh Tiểu đường tuýp 2", "Các biện pháp điều trị bệnh Tiểu đường tuýp 2"], evidence_populations: ["general", "general"], evidence_uncertain: [true, false], evidence_conditional: [true, true]},
  {id: "e74e94a63867a9b7530796aa06a748ce", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "0febfefa9ff6ff5ae59aab7464f60c7a", evidence_ids: ["21f548961efcb1aa7ac6e51e68bdecd2", "d1e34a2d43aeef11e6f825e0dce192cf"], evidence_texts: ["Kiểm soát đường huyết: có thể dùng thuốc viên hoặc tiêm insulin tùy mức độ đường huyết và giai đoạn bệnh.", "Các thuốc viên có nhiều loại: metformin, gliclazid, sitaglyptin,.."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Các biện pháp điều trị bệnh Tiểu đường tuýp 2", "Các biện pháp điều trị bệnh Tiểu đường tuýp 2"], evidence_populations: ["general", "general"], evidence_uncertain: [true, false], evidence_conditional: [true, false]},
  {id: "e0e67be28cbf9cff1f2656dc0e27a6f1", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "f7b56f9a4e0deb09e6058898022c7d60", evidence_ids: ["3cc38366464de105abe5003ff496416f"], evidence_texts: ["Các thuốc viên có nhiều loại: metformin, gliclazid, sitaglyptin,.."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Các biện pháp điều trị bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "42dd734e76927229c29f83225d419567", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "506bbfe0792e40c5603aa119c00c23b4", evidence_ids: ["a2d839517dbe150c6a04657423514871"], evidence_texts: ["Điều trị tăng huyết áp: dùng các thuốc ức chế men chuyển/ức chế thụ thể đặc biệt khi có protein niệu (captopril, ibesartan, losartan..)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Các biện pháp điều trị bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [true]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DIEU_TRI_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "550b828b7628a7dcbbc9e75636c27e96", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "902cc068d717116c36d8e28339c9b0a7", evidence_ids: ["50e2eb3c3de03248d68067565ddc2264"], evidence_texts: ["Đường huyết lúc đói (nhịn ăn >8-14h) >7 mmol trong 2 buổi sáng khác nhau"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "867ba3ba9d92d93b88115346a497a074", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "3e79c3dbb36f8339e92c49a418d36f8a", evidence_ids: ["934921f6a1bbe3fb229b9c349be255dc"], evidence_texts: ["HbA1C (định lượng bằng phương pháp sắc kí lỏng) >6,5%"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "219269341c60aec214c7356e27c31bfc", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "80c0d6d1be188a805b7ab35cfb698092", evidence_ids: ["d943fbc171f7375876dc6b0673309738"], evidence_texts: ["Soi đáy mắt: tìm các tổn thương võng mạc"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DUOC_CHAN_DOAN_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "0e87fec3773a7d016d4eb60ee3a43024", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "16c8ec6c83295ad0d3d43135c3afaa05", evidence_ids: ["c1ddbffe518c4cc3b93f66c7ee321194"], evidence_texts: ["Tiểu đường tuýp 2 là bệnh mà có sự đề kháng insulin, có nghĩa là cơ thể sử dụng rất kém insulin (mặc dù insulin vẫn tiết ra)."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Tổng quan bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:LA_PHAN_LOAI_CUA]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "be70aed99c0667ccbc6c7e2ad0f378bf", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "17c521a57793c2963b558c9e2cdc6733", evidence_ids: ["273ae9eb0a28cab0e648f5929a8b6ce3"], evidence_texts: ["Chế độ ăn lành mạnh: ít chất béo, mỡ động vật."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Phòng ngừa bệnh Tiểu đường tuýp 2"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "79bb0e5b9e1a0120f77d0563aa38b993", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "602d425cb8e033b4c75cd8e1c52e5fff", evidence_ids: ["b8050e276a2af05d2a55019e5d69651d", "50745eec9fd1a6e9f4bd08115cb9bac5"], evidence_texts: ["Tập thể dục đều đặn: ít nhất 30 phút mỗi ngày, 5 ngày mỗi tuần.", "Tập thể dục làm tăng nhạy cảm của tế bào với insulin"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042"], evidence_sections: ["Phòng ngừa bệnh Tiểu đường tuýp 2", "Phòng ngừa bệnh Tiểu đường tuýp 2"], evidence_populations: ["general", "general"], evidence_uncertain: [false, false], evidence_conditional: [false, false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:PHONG_NGUA_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "096984db794a9017b79bd33be22920f8", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Tổng quan bệnh Tiểu đường tuýp 2", text: "Tiểu đường (đái tháo đường) là một bệnh rối loạn chuyển hóa mạn tính, trong đó cơ thể không sử dụng được glucose do thiếu hụt sản xuất insulin hoặc không sử dụng được insulin hoặc cả hai. Bình thường cơ thể lấy năng lượng từ các thành phần glucose, lipid, protein. Trong đó glucose cung cấp nguồn năng lượng chính cho các tế bào, cho não, cơ…hoạt động. Nhưng muốn sử dụng được glucose thì cần phải có insulin. Insulin là một hormone do tuyến tụy nội tiết sản xuất ra. Insulin giúp cho đường (glucose) từ máu di chuyển vào tế bào, từ đó chuyển hóa và tạo ra năng lượng", block_index: 0},
  {id: "992df5dde150c5b6a6aebbc07b59b26c", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Tổng quan bệnh Tiểu đường tuýp 2", text: "Tiểu đường gồm hai thể chính là tiểu đường tuýp 1 và tiểu đường tuýp 2 . Tiểu đường tuýp 2 là bệnh mà có sự đề kháng insulin, có nghĩa là cơ thể sử dụng rất kém insulin (mặc dù insulin vẫn tiết ra). Phản ứng tự nhiên của cơ thể là sẽ càng tăng tiết insulin trong giai đoạn đầu, đến một lúc nào đó tế bào beta đảo tụy suy giảm chức năng, không thể tiết insulin đầy đủ, lúc đó cần phải cung cấp insulin ngoại sinh cho cơ thể. Trước đây tiểu đường tuýp 2 được gọi là tiểu đường không phụ thuộc insulin, nhưng hiện nay nó không còn thực sự đúng nữa. Vì như đã trình bày, đến một thời điểm vẫn phải cung cấp insulin ngoại sinh cho cơ thể.", block_index: 1},
  {id: "45706ed699b840fde45064c05f4d6de0", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Tổng quan bệnh Tiểu đường tuýp 2", text: "Tiểu đường tuýp 2 có nguy hiểm không?", block_index: 2},
  {id: "eeb281748f6a426479d3a01b37643021", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Tổng quan bệnh Tiểu đường tuýp 2", text: "Tiểu đường tuýp 2 không gây nguy hiểm đến tính mạng ngay lập tức (trừ khi có biến chứng cấp tính như hôn mê tăng áp lực thẩm thấu) nhưng về lâu dài nó gây ra nhiều biến chứng mạn tính, gây tổn thương nhiều cơ quan quan trọng của cơ thể (mạch vành, thận, cơ quan tiêu hóa..). Nếu bệnh nhân bị tiểu đường mà mắc thêm các bệnh lí khác như nhiễm trùng, chấn thương, nhồi máu cơ tim…tiên lượng sẽ xấu hơn nhiều so với người không mắc tiểu đường.", block_index: 3},
  {id: "7c6ee82cebd82d29023f631b343c1b40", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Nguyên nhân bệnh Tiểu đường tuýp 2", text: "Nguyên nhân tiểu đường tuýp 2 vẫn chưa được biết. Bệnh thường do nhiều yếu tố phối hợp và cũng có sự góp phần của yếu tố di truyền", block_index: 4},
  {id: "63c49cc69a49c5e964fa9d92f71bcd1a", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2", text: "Tiểu đường tuýp 2 thường khởi phát từ từ. Đa phần là tình cờ phát hiện. Hoặc bệnh nhân có thể đi khám vì một số triệu chứng bao gồm:", block_index: 5},
  {id: "5b01c06aa5e4a5b27e3a15e081892240", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2", text: "Những triệu chứng kinh điển của tiểu đường:", block_index: 6},
  {id: "5d6936fb65d46d5944d3a40bf5200067", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2", text: "Ăn nhiều", block_index: 7},
  {id: "82ff85da3affdb999dc116e9736e649e", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2", text: "Uống nhiều (hay khát nước)", block_index: 8},
  {id: "068e33c1aae5004ac7ec4c07750a1816", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2", text: "Tiểu nhiều (do đường trong nước tiểu cao, gây lợi niệu thẩm thấu)", block_index: 9},
  {id: "270effbe1cd17a7444079a54fae50ce4", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2", text: "Gầy nhiều (gầy sút cân): bệnh nhân tiểu đường tuýp 2 thường có thể trạng béo, nhưng khi có triệu chứng tăng đường huyết không kiểm soát, hoặc tiểu đường mới phát hiện, họ có thể có giai đoạn sụt cân không rõ lí do, ngoài ý muốn.", block_index: 10},
  {id: "2d49893f0ddbcaba312b75a60b9f60d1", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2", text: "Triệu chứng khi có biến chứng:", block_index: 11},
  {id: "4ec49c96cea102ab08c74bca4a90a532", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng cấp tính", text: "Hôn mê tăng áp lực thẩm thấu: là biến chứng cấp tính, thường găp ở tiểu đường tuýp 2 (tuýp 1 hay gặp nhiễm toan ceton). Biểu hiện yếu, mệt mỏi, khát nước, khô da, chuột rút, mạch nhanh, tụt huyết áp (dấu hiệu mất nước), rối loạn ý thức (lơ mơ, ngủ gà, hôn mê).Tình trạng này tiến triển từ từ trong vài ngày đến vài tuần. Biến chứng này cần phải điều trị cấp cứu.", block_index: 12},
  {id: "2fd75299f95022ecdce2af2de2b7ea88", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng mạn tính", text: "Nhìn mờ (do biến chứng võng mạc, đục thủy tinh thể)", block_index: 13},
  {id: "876fed16910559ad902175d0145b83a7", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng mạn tính", text: "Đau ngực thường không điển hình (do biến chứng mạch vành)", block_index: 14},
  {id: "10a1fc8923df671145f47d2189edd459", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng mạn tính", text: "Tê bì dị cảm ở bàn chân (biến chứng thần kinh)", block_index: 15},
  {id: "85937cd4f18b9a8c198a9d5413cf3ae1", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng mạn tính", text: "Loét, nhiễm trùng bàn chân", block_index: 16},
  {id: "dbe5218a2d7083195924c760054fa9f1", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng mạn tính", text: "Đầy bụng, chậm tiêu, nuốt khó (biến chứng thần kinh tự động gây liệt dạ dày, thực quản)", block_index: 17},
  {id: "703c9972b8bea7df8fa03527106f9a60", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 2 > Biến chứng mạn tính", text: "Đau cách hồi chi dưới (đau khi đi lại, đỡ khi nghỉ, do biến chứng mạch máu). Ngoài đau chân còn có, teo cơ, da khô, chi lạnh, mạch bắt yếu. Nặng hơn có thể gây ra hoại tử khô các ngón chân, nguy cơ phải tháo ngón, cắt cụt.", block_index: 18},
  {id: "60fecfb768e715bc8f5e57e208c6effd", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 2", text: "Béo phì: tình trạng thừa cân làm tăng sự đề kháng insulin", block_index: 19},
  {id: "9ead641278ecf5ebaa7bd000dcd32452", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 2", text: "Lối sống tĩnh tại: ít vận động,", block_index: 20},
  {id: "07ea7ed70c3044daae97ea965ab6e1e0", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 2", text: "Tiền sử gia đình có người tiểu đường tuýp 2", block_index: 21},
  {id: "9f1391242089960e9d290b0f3eb6a779", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 2", text: "Tuổi: nguy cơ mắc bệnh tăng theo tuổi", block_index: 22},
  {id: "4814d681ffab0933f2a4bcee7f4f15e1", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 2", text: "Tiền sử mắc tiểu đường thai kì ở nữ", block_index: 23},
  {id: "942f4049ab01486c4a186fcc4a96610f", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 2", text: "Hội chứng buồng trứng đa nang", block_index: 24},
  {id: "eebce192e220d50012589bf75d6c7148", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 2", text: "Tăng huyết áp", block_index: 25},
  {id: "00571e9a0588409267d1851894bff7b9", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 2", text: "Rối loạn mỡ máu", block_index: 26},
  {id: "c5b3df12f8c3596d666811d633233516", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Phòng ngừa bệnh Tiểu đường tuýp 2", text: "Chế độ ăn lành mạnh: ít chất béo, mỡ động vật. Ăn nhiều rau xanh, hoa quả", block_index: 27},
  {id: "838d6e26670aa3ae937a8f990efef10d", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Phòng ngừa bệnh Tiểu đường tuýp 2", text: "Tập thể dục đều đặn: ít nhất 30 phút mỗi ngày, 5 ngày mỗi tuần. Tập thể dục làm tăng nhạy cảm của tế bào với insulin", block_index: 28},
  {id: "7efb34388b5ee943e78f5bf954fbbb71", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Phòng ngừa bệnh Tiểu đường tuýp 2", text: "Giảm cân: làm giảm sự đề kháng insulin", block_index: 29},
  {id: "98b97110bee6f239bdedae9d7522b667", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Phòng ngừa bệnh Tiểu đường tuýp 2", text: "Kiểm soát huyết áp", block_index: 30},
  {id: "04f8649a54ed234847a4c5a5e7bf93ec", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Phòng ngừa bệnh Tiểu đường tuýp 2", text: "Điều trị các rối loạn chuyển hóa khác: rối loạn lipid máu", block_index: 31},
  {id: "3797c49faf37165c93ef03806ae901ff", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Chẩn đoán tiểu đường nói chung (theo hiệp hội đái tháo đường Mỹ):", block_index: 32},
  {id: "6033e972386332604225ed5f8a591ba7", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Đường huyết bất kì >11,1 mmol/l, kèm triệu chứng của tăng đường huyết (ăn nhiều, uống nhiều, tiểu nhiều, gầy nhiều)", block_index: 33},
  {id: "782f1db4339741bb562f6a31395b946e", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Đường huyết lúc đói (nhịn ăn >8-14h) >7 mmol trong 2 buổi sáng khác nhau", block_index: 34},
  {id: "eeaec95f8c67f083d217bf67dd8ec337", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Đường huyết 2 giờ sau khi uống 75g glucose >11,1 mmol/l (nghiệm pháp tăng đường huyết)", block_index: 35},
  {id: "f48c08054d51ebd52c5e7751507ad65c", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "HbA1C (định lượng bằng phương pháp sắc kí lỏng) >6,5%", block_index: 36},
  {id: "a89c961bbe3733271d69c2dee07feda4", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Ngoài ra:", block_index: 37},
  {id: "d8eeed4b5caa1fe047d20667e81b8e53", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Nghĩ đến tiểu đường tuýp 2 khi: xuất hiện ở người lớn >30 tuổi, triệu chứng lâm sàng không rầm rộ (phát hiện tình cờ), thể trạng béo, tiền sử đái tháo đường thai kì ở nữ", block_index: 38},
  {id: "efbd7a8fed6225f4ab89d736502f3800", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Các xét nghiệm khác: Cholesterol , HDL-C , LDL-C , Triglycerid, tổng phân tích nước tiểu tìm protein niệu , xét nghiệm nước tiểu 24h", block_index: 39},
  {id: "2a73b15242a03a6acd0f026ecda9b43c", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Soi đáy mắt: tìm các tổn thương võng mạc", block_index: 40},
  {id: "f090915223a52346be90cc54bd213d3a", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Điện tâm đồ: tìm các dấu hiệu của bệnh mạch vành", block_index: 41},
  {id: "85b45b869161194065037c8312dbb3ac", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Đo chỉ số huyết áp cổ chan-cánh tay (ABI) phát hiện bệnh động mạch chi dưới", block_index: 42},
  {id: "13dfd3159317bed63ba378b9ef8f97c9", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 2", text: "Siêu âm doppler mạch máu", block_index: 43},
  {id: "3b05c24ae81af4ed1da9c81f1788de75", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp điều trị bệnh Tiểu đường tuýp 2", text: "Tiểu đường tuýp 2 có chữa được không?", block_index: 44},
  {id: "76a1c8eb10bf2cb1ee948882dae90b49", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp điều trị bệnh Tiểu đường tuýp 2", text: "Hiện nay chưa thể chữa khỏi được tiểu đường. Điều cần làm là kiểm soát tốt đường máu và điều trị các bệnh lí kèm theo", block_index: 45},
  {id: "cd729d821dd4df55fba2d2bee16af8d6", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp điều trị bệnh Tiểu đường tuýp 2", text: "Kiểm soát đường huyết: có thể dùng thuốc viên hoặc tiêm insulin tùy mức độ đường huyết và giai đoạn bệnh. Các thuốc viên có nhiều loại: metformin, gliclazid, sitaglyptin,.. Hiện nay có nhiều loại thuốc mới đem lại hiệu quả tốt: empagliflozin, dapagliflozin… Khi cần dùng insulin thì phải dùng theo phác đồ, tuân thủ giờ tiêm và liều lượng tránh bị tụt đường huyết. Các loại insulin gồm có: insulin thường (tác dụng rất nhanh và nhanh, insulin Lispro, Actrapid..), insulin bán chậm (NPH, Lente..), insulin chậm (ultralente..), insulin hỗn hợp (Mixtard..), insulin nền (Lantus)", block_index: 46},
  {id: "e59145703ff21936b86b34f8b1c44c8c", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp điều trị bệnh Tiểu đường tuýp 2", text: "Điều trị tăng huyết áp: dùng các thuốc ức chế men chuyển/ức chế thụ thể đặc biệt khi có protein niệu (captopril, ibesartan, losartan..)", block_index: 47},
  {id: "6276ebda438649511b4f7cda9faacdeb", source_key: "type2", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-2-3042", title: "Tiểu đường tuýp 2: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp điều trị bệnh Tiểu đường tuýp 2", text: "Điều trị rối loạn lipid máu: liệu pháp statin. Các thuốc thường dùng: rosuvastatin, atorvastatin..", block_index: 48}
] AS row
MERGE (n:SourceParagraph {id: row.id})
SET n.source_key = row.source_key, n.source_url = row.source_url, n.title = row.title, n.section = row.section, n.text = row.text, n.block_index = row.block_index
}

MATCH (a:Entity)-[r]->(b:Entity) RETURN a, r, b;
