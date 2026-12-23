// kb_diabetes01.cypher | Neo4j 5+ | UTF-8

CALL {
UNWIND [
  {id: "09ad0c2ec57089ad4162dca99cfcd86c", name: "Nhiễm toan ceton"},
  {id: "25ab639875e76660b7646886de175f3b", name: "Tổn thương thần kinh"}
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
  {id: "9067b51f49ed7710d6c0c9b16b216f55", name: "Đái tháo đường tuýp 1"},
  {id: "16c8ec6c83295ad0d3d43135c3afaa05", name: "Đái tháo đường"},
  {id: "aea356d6ad39e48113cc6f34c4404d73", name: "Bệnh võng mạc đái tháo đường"}
] AS row
MERGE (n:Disease {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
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
  {id: "bf4622a2c47fcd8fc794a37830b09ea3", name: "Kiểm soát huyết áp"},
  {id: "506bbfe0792e40c5603aa119c00c23b4", name: "Thuốc ức chế men chuyển"}
] AS row
MERGE (n:Treatment {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "451f188cf67e7c587554d528e5e8ea7f", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "09ad0c2ec57089ad4162dca99cfcd86c", evidence_ids: ["2ce1e57fa4d1941483768d065ec3cbe1"], evidence_texts: ["Hôn mê nhiễm toan ceton: yếu, mệt mỏi, khát nước, khô da, chuột rút, mạch nhanh, tụt huyết áp (dấu hiệu mất nước), rối loạn ý thức (lơ mơ, ngủ gà, hôn mê), buồn nôn, thở nhanh, hơi thở mùi táo thối."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng cấp tính"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "dea9464939ae5ab9c5f1ddd3b4b19a93", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "aea356d6ad39e48113cc6f34c4404d73", evidence_ids: ["cd24c8415ab962a05f08f10048075e64"], evidence_texts: ["Nhìn mờ (do biến chứng võng mạc, đục thủy tinh thể)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng mạn tính"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "2e7992f3cf593eab4dd2f7abf4adbb78", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "25ab639875e76660b7646886de175f3b", evidence_ids: ["4bee1a9d979722f14053c92ba9a777f5", "f98ad6e71afe25575e7e8f7c59ced7a2"], evidence_texts: ["Tê bì dị cảm ở bàn chân (biến chứng thần kinh)", "Đầy bụng, chậm tiêu, nuốt khó (biến chứng thần kinh tự động gây liệt dạ dày, thực quản)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng mạn tính", "Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng mạn tính"], evidence_populations: ["general", "general"], evidence_uncertain: [false, false], evidence_conditional: [false, false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:CO_BIEN_CHUNG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "dd4b9c22b7617183a5c533c18fe282f7", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "aac2f835c0cb72b2b1befcf8f03a52a3", evidence_ids: ["2a4e2ffdb419b3dd3b1eeb4d485774e0"], evidence_texts: ["Ăn nhiều"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "ee1b1f5f380906409f5edcf9c7010416", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "bd88de38ebd51cc4778a29a931ab2dea", evidence_ids: ["9f1c354220c0227b04af62f173e78f84"], evidence_texts: ["Uống nhiều (hay khát nước)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "44a2fdbaeb4b1c43a17322a5d8dd3946", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "ad068ef0088e7426e2c31f714b7e442f", evidence_ids: ["037aecdc4edfa99c3ef691dabb3b7b26"], evidence_texts: ["Tiểu nhiều (do đường trong nước tiểu cao, gây lợi niệu thẩm thấu)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "ea0dfd80b00f41dca1bd2468a75436b7", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "f9829f06a205addea2be5be0862e6ec8", evidence_ids: ["eb2e38290a88b941968d7d9db3f6bae9"], evidence_texts: ["Gầy nhiều (gầy sút cân)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Triệu chứng bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:CO_TRIEU_CHUNG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "b965eb37ffb5b717678952d59702c43a", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "433ec74aeb5635557aa1d6b52322eb30", evidence_ids: ["01f1337fbdae3b2ffe13886dad542146"], evidence_texts: ["Tiền sử gia đình: gia đình có bố hoặc mẹ mắc tiểu đường tuýp 1 thì con cái có nguy cơ mắc bệnh cao hơn"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Đối tượng nguy cơ bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [true], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:CO_YEU_TO_NGUY_CO]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "ae67b1484eaff4c2133bbac4076d3a37", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "17c521a57793c2963b558c9e2cdc6733", evidence_ids: ["75c822c094ce380702bfee9627878700"], evidence_texts: ["Chế độ ăn phù hợp: đủ chất đạm, chất béo, đường, vitamin, muối khoáng và nước với khối lượng hợp lí"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Các biện pháp điều trị bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "2567941312b27668728c86b2bac80c94", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "602d425cb8e033b4c75cd8e1c52e5fff", evidence_ids: ["4f6476956e426f2465d8de1d6bcaa94c"], evidence_texts: ["Tập thể dục đều đặn: 30 phút mỗi ngày, 5 ngày mỗi tuần"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Các biện pháp điều trị bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "273898e7f99b7d8128812c8ea9be3c7a", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "a36cd83d61ee5659ace0c3aa3fc8f368", evidence_ids: ["5137ae8f20599bf1ee40270accf46e0f"], evidence_texts: ["Kiểm soát đường huyết: đối với tuýp 1 thì kiểm soát bằng insulin ngoại sinh là chủ yếu."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Các biện pháp điều trị bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [true]},
  {id: "ae6fece795b0cde7409e8b3efbecbd5f", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "bf4622a2c47fcd8fc794a37830b09ea3", evidence_ids: ["f6a280b22e097536cab2396966b9741c"], evidence_texts: ["Kiểm soát huyết áp: ưu tiên ức chế men chuyển/ức chế thụ thể khi có biến chứng thận (captopril, ibesartan, losartan..)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Các biện pháp điều trị bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [true]},
  {id: "25dceaeed88b270dacc496905c2e8355", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "506bbfe0792e40c5603aa119c00c23b4", evidence_ids: ["7f08a8e4a659df7ed433480d064f3dd9"], evidence_texts: ["Kiểm soát huyết áp: ưu tiên ức chế men chuyển/ức chế thụ thể khi có biến chứng thận (captopril, ibesartan, losartan..)"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Các biện pháp điều trị bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [true]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DIEU_TRI_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "2df8c9fabb51d7332078f2e0ab9e0860", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "902cc068d717116c36d8e28339c9b0a7", evidence_ids: ["4107186bdab685c107ffe137e95f2aeb"], evidence_texts: ["Đường huyết lúc đói (nhịn ăn >8-14h) >7 mmol trong 2 buổi sáng khác nhau"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "90a11e705116af46c90d27ea469b365f", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "3e79c3dbb36f8339e92c49a418d36f8a", evidence_ids: ["9128a4df03d1ce297509c9976e5c4bb8"], evidence_texts: ["HbA1C (định lượng bằng phương pháp sắc kí lỏng) >6,5%"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "d879a46ee529bf68b9cfbb7d342ae26f", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "80c0d6d1be188a805b7ab35cfb698092", evidence_ids: ["a0bd588da5f2934f7f706f6586984820"], evidence_texts: ["Soi đáy mắt: tìm các tổn thương võng mạc"], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DUOC_CHAN_DOAN_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "c2f37704bec92018dabdb9cf19bb5860", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "16c8ec6c83295ad0d3d43135c3afaa05", evidence_ids: ["e81719dcf960f5eea8b777dcc1f69f32"], evidence_texts: ["Tiểu đường tuýp 1 (trước đây còn gọi là tiểu đường phụ thuộc insulin) là bệnh mà có sự phá hủy tế bào beta của đảo tụy (tế bào tiết insulin), gây ra sự thiếu hụt insulin và phải sử dụng nguồn insulin từ bên ngoài đưa vào cơ thể."], evidence_source_urls: ["https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041"], evidence_sections: ["Tổng quan bệnh Tiểu đường tuýp 1"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:LA_PHAN_LOAI_CUA]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "529f3c815b9a492879a0c9b9b2d380e0", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Tổng quan bệnh Tiểu đường tuýp 1", text: "Tiểu đường tuýp 1 là gì?", block_index: 0},
  {id: "27081f74e660f84b77e1f8df84b8a4f9", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Tổng quan bệnh Tiểu đường tuýp 1", text: "Tiểu đường (đái tháo đường) là một bệnh rối loạn chuyển hóa mạn tính, trong đó cơ thể không sử dụng được glucose do thiếu hụt sản xuất insulin hoặc không sử dụng được insulin hoặc cả hai. Bình thường cơ thể lấy năng lượng từ các thành phần glucose, lipid, protein. Trong đó glucose cung cấp nguồn năng lượng chính cho các tế bào, cho não, cơ…hoạt động. Nhưng muốn sử dụng được glucose thì cần phải có insulin. Insulin là một hormone do tuyến tụy nội tiết sản xuất ra. Insulin giúp cho đường (glucose) từ máu di chuyển vào tế bào, từ đó chuyển hóa và tạo ra năng lượng", block_index: 1},
  {id: "df51e8e4259326dd171835ac3fd0e568", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Tổng quan bệnh Tiểu đường tuýp 1", text: "Tiểu đường gồm hai thể chính là tiểu đường tuýp 1 và tiểu đường tuýp 2. Tiểu đường tuýp 1 (trước đây còn gọi là tiểu đường phụ thuộc insulin) là bệnh mà có sự phá hủy tế bào beta của đảo tụy (tế bào tiết insulin), gây ra sự thiếu hụt insulin và phải sử dụng nguồn insulin từ bên ngoài đưa vào cơ thể.", block_index: 2},
  {id: "3ccae00c4fe3cfc66f232391199fe355", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Nguyên nhân bệnh Tiểu đường tuýp 1", text: "Tiểu đường tuýp 1 nguyên nhân là gì?", block_index: 3},
  {id: "868d13f83961b19769d29b0df97b8374", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Nguyên nhân bệnh Tiểu đường tuýp 1", text: "Nguyên nhân chính xác của tiểu đường tuýp 1 vẫn chưa được biết. Các tế bào của hệ miễn dịch của cơ thể, bình thường chỉ chống lại các tác nhân gây hại, vì một lí do nào đó đã phá hủy các tế bào tiết insulin. Nguyên nhân gây ra tình trạng đó vẫn còn đang được tiếp tục nghiên cứu.", block_index: 4},
  {id: "9e8b84b0fe76bf0952cf6868f0760cd5", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Nguyên nhân bệnh Tiểu đường tuýp 1", text: "Tiểu đường tuýp 1 có di truyền không ?", block_index: 5},
  {id: "c8784a50dbf12820d4c7ced195590453", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Nguyên nhân bệnh Tiểu đường tuýp 1", text: "Người ta nhận thấy tiểu đường tuýp 1 có thể liên quan đến sự phơi nhiễm với virus, và có yếu tố liên quan đến di truyền. Nhưng không phải bố mẹ mắc tiểu đường tuýp 1 thì con cái chắc chắn sẽ bị bệnh.", block_index: 6},
  {id: "e31bbb5f6a1a219acd79c6572146b91c", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1", text: "Tiểu đường tuýp 1 thường khởi phát nhanh, rầm rộ. Triệu chứng tiểu đường tuýp 1 bao gồm:", block_index: 7},
  {id: "04a167a34882f8de69548f5da757d216", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1", text: "Những triệu chứng kinh điển của tiểu đường:", block_index: 8},
  {id: "90c3e03e9e30f0455f13f76145221ea4", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1", text: "Ăn nhiều", block_index: 9},
  {id: "6c789cd26f1b154d2b9cf75b523d3d22", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1", text: "Uống nhiều (hay khát nước)", block_index: 10},
  {id: "bc0b7675391145b7abbc83468809c65f", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1", text: "Tiểu nhiều (do đường trong nước tiểu cao, gây lợi niệu thẩm thấu)", block_index: 11},
  {id: "8b3f50df19f9f580c86b396ada56737a", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1", text: "Gầy nhiều (gầy sút cân)", block_index: 12},
  {id: "ed1d39cc6fa06e6ea5169a57f0da34ef", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1", text: "Triệu chứng khi có biến chứng:", block_index: 13},
  {id: "50229f00750412211c02802a969b2935", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng cấp tính", text: "Hôn mê nhiễm toan ceton: yếu, mệt mỏi, khát nước, khô da, chuột rút, mạch nhanh, tụt huyết áp (dấu hiệu mất nước), rối loạn ý thức (lơ mơ, ngủ gà, hôn mê), buồn nôn, thở nhanh, hơi thở mùi táo thối. Biến chứng này cần phải điều trị cấp cứu.", block_index: 14},
  {id: "c4e1ae7a3a0881cbdaf9b88a51502131", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng mạn tính", text: "Nhìn mờ (do biến chứng võng mạc, đục thủy tinh thể)", block_index: 15},
  {id: "a8d996d0d1d6e61cbda0a3fc1b17372f", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng mạn tính", text: "Đau ngực thường không điển hình (do biến chứng mạch vành)", block_index: 16},
  {id: "7bb4c91a9820a8614f2e3772e39418ed", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng mạn tính", text: "Tê bì dị cảm ở bàn chân (biến chứng thần kinh)", block_index: 17},
  {id: "90673326d55b981f08ebfb69a719c84d", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng mạn tính", text: "Loét, nhiễm trùng bàn chân", block_index: 18},
  {id: "9a6ce8a625532bbcf4052e9e226432a4", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Triệu chứng bệnh Tiểu đường tuýp 1 > Biến chứng mạn tính", text: "Đầy bụng, chậm tiêu, nuốt khó (biến chứng thần kinh tự động gây liệt dạ dày, thực quản)", block_index: 19},
  {id: "a9223c19d7d705cc89cee00387659b6a", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 1", text: "Tiền sử gia đình: gia đình có bố hoặc mẹ mắc tiểu đường tuýp 1 thì con cái có nguy cơ mắc bệnh cao hơn", block_index: 20},
  {id: "da5b76b0b4ac2ea0b1a481644e34495b", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 1", text: "Các yếu tố môi trường: phơi nhiễm với virus như Coxsackie, Rubella có thể khởi phát tình trạng phá hủy tế bào beta đảo tụy", block_index: 21},
  {id: "73d881692c92c624449be98cbddb7471", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Đối tượng nguy cơ bệnh Tiểu đường tuýp 1", text: "Địa lý: người ta nhận thấy ở một số quốc gia như Phần Lan, Thụy Điển có tỉ lệ mắc tiểu đường tuýp 1 cao hơn", block_index: 22},
  {id: "9ffa74ecfc30be4ed19469cbacd5da32", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Phòng ngừa bệnh Tiểu đường tuýp 1", text: "Hiện vẫn chưa có cách nào để phòng ngừa tiểu đường tuýp 1. Các nhà khoa học vẫn đang tiếp tục nghiên cứu các biện pháp để ngăn chặn bệnh tiến triển ở những người mới được chẩn đoán.", block_index: 23},
  {id: "2b28b7052a368554ddb55cde36249bba", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "Chẩn đoán tiểu đường nói chung (theo hiệp hội đái tháo đường Mỹ):", block_index: 24},
  {id: "338376a39392ec78715431cbc0022700", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "Đường huyết bất kì >11,1 mmol/l, kèm triệu chứng của tăng đường huyết (ăn nhiều, uống nhiều, tiểu nhiều, gầy nhiều)", block_index: 25},
  {id: "39d37a0396149eecb5a90996fca0d61b", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "Đường huyết lúc đói (nhịn ăn >8-14h) >7 mmol trong 2 buổi sáng khác nhau", block_index: 26},
  {id: "ccd187da5705b0094019df8d383de309", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "Đường huyết 2 giờ sau khi uống 75g glucose >11,1 mmol/l (nghiệm pháp tăng đường huyết)", block_index: 27},
  {id: "42decac5e851c0027c909aeac130b32d", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "HbA1C (định lượng bằng phương pháp sắc kí lỏng) >6,5%", block_index: 28},
  {id: "cc4ae30c4439990400ee3fef4e7f9422", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "Ngoài ra:", block_index: 29},
  {id: "a2ba513282946b58c7fbf90f7c7fdd60", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "Nghĩ đến tiểu đường tuýp 1 khi: tuổi khởi phát <30, triệu chứng rầm rộ, tiền sử gia đình có người bị bệnh, mắc bệnh tự miễn khác. Xét nghiệm có kháng thể kháng đảo tụy, định lượng insulin máu thấp hoặc bằng 0.", block_index: 30},
  {id: "fbb7d5b66989064883c6659367c3b7ac", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "Các xét nghiệm khác: Cholesterol , HDL-C , LDL-C , Triglycerid, tổng phân tích nước tiểu tìm protein niệu , xét nghiệm nước tiểu 24h", block_index: 31},
  {id: "2695c0462cdb4a068881aa731f0bed69", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "Soi đáy mắt: tìm các tổn thương võng mạc", block_index: 32},
  {id: "c03fc7f73ea7e0d8ad0e787bdfe52a3c", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp chẩn đoán bệnh Tiểu đường tuýp 1", text: "Điện tâm đồ: tìm các dấu hiệu của bệnh mạch vành", block_index: 33},
  {id: "6b923cd0562c88cfe04625c2d2a4ff4c", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp điều trị bệnh Tiểu đường tuýp 1", text: "Chế độ ăn phù hợp: đủ chất đạm, chất béo, đường, vitamin, muối khoáng và nước với khối lượng hợp lí", block_index: 34},
  {id: "7b33cf75287c633993591e341f7a1d36", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp điều trị bệnh Tiểu đường tuýp 1", text: "Tập thể dục đều đặn: 30 phút mỗi ngày, 5 ngày mỗi tuần", block_index: 35},
  {id: "e515d0d8086a352fe4e53082af614237", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp điều trị bệnh Tiểu đường tuýp 1", text: "Kiểm soát đường huyết: đối với tuýp 1 thì kiểm soát bằng insulin ngoại sinh là chủ yếu. Dùng theo phác đồ, tuân thủ giờ tiêm và liều lượng tránh bị tụt đường huyết. Các loại insulin gồm có: insulin thường (tác dụng rất nhanh và nhanh, insulin Lispro, Actrapid..), insulin bán chậm (NPH, Lente..), insulin chậm (ultralente..), insulin hỗn hợp (Mixtard..), insulin nền (Lantus)", block_index: 36},
  {id: "587606a81929fb039f7c1c9b98b16bc4", source_key: "type1", source_url: "https://www.vinmec.com/vie/benh/tieu-duong-tuyp-1-3041", title: "Tiểu đường tuýp 1: Nguyên nhân, triệu chứng, chẩn đoán và điều trị | Vinmec", section: "Các biện pháp điều trị bệnh Tiểu đường tuýp 1", text: "Kiểm soát huyết áp: ưu tiên ức chế men chuyển/ức chế thụ thể khi có biến chứng thận (captopril, ibesartan, losartan..)", block_index: 37}
] AS row
MERGE (n:SourceParagraph {id: row.id})
SET n.source_key = row.source_key, n.source_url = row.source_url, n.title = row.title, n.section = row.section, n.text = row.text, n.block_index = row.block_index
}

MATCH (a:Entity)-[r]->(b:Entity) RETURN a, r, b;
