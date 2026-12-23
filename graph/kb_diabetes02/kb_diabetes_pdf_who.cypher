// kb_diabetes_pdf_who.cypher | Neo4j 5+ | UTF-8

CALL {
UNWIND [
  {id: "5164ed3280792351e7012fccc98acd2b", name: "Mù lòa"},
  {id: "f0d85dbd806aa42ed769abc384cba50b", name: "Tổn thương thận"},
  {id: "3576351437a39aeab98585492a06240b", name: "Bệnh tim mạch"},
  {id: "43a4fe86a8cd37d688fb4be461a5af3e", name: "Đột quỵ"},
  {id: "3bce49f731c64fd2dfe005ec1cec5f59", name: "Cắt cụt chi dưới"},
  {id: "25ab639875e76660b7646886de175f3b", name: "Tổn thương thần kinh"},
  {id: "c44f4f428e2908642be5c78bfb4d8865", name: "Loét bàn chân"}
] AS row
MERGE (n:Complication {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "f1f62bfd99c83d913932601fc9fc0790", name: "Đo đường huyết"},
  {id: "e1d081f02a06769e64d1e6a417470906", name: "Tầm soát trước sinh"},
  {id: "53861420c5e7b83573052d46d0986de3", name: "Tầm soát bệnh thận"},
  {id: "40451e247b08e3fbb8c1e1168bf620e1", name: "Khám mắt"}
] AS row
MERGE (n:DiagnosticTest {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "16c8ec6c83295ad0d3d43135c3afaa05", name: "Đái tháo đường"},
  {id: "5763ba6ccd91d4075b2abb182c02eb49", name: "Bệnh thận đái tháo đường"},
  {id: "24a72f792b462e70385dea8c94d65919", name: "Đái tháo đường tuýp 2"},
  {id: "9067b51f49ed7710d6c0c9b16b216f55", name: "Đái tháo đường tuýp 1"},
  {id: "3310e9ca32e64dac72f52babef13960b", name: "Đái tháo đường thai kỳ"},
  {id: "aea356d6ad39e48113cc6f34c4404d73", name: "Bệnh võng mạc đái tháo đường"}
] AS row
MERGE (n:Disease {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "b4ecc6532d1cd224ce6f3257bbac40c4", name: "Hút thuốc lá"},
  {id: "3ff155bbd04be6f67efe708df5f96a8f", name: "Thừa cân, béo phì"},
  {id: "39ff0393efd8431aa8ce27c36bc3b904", name: "Ít vận động"},
  {id: "433ec74aeb5635557aa1d6b52322eb30", name: "Tiền sử gia đình"},
  {id: "da3e276511de669d1bffd10c90ed31e5", name: "Tiền sử đái tháo đường thai kỳ"},
  {id: "649f0a13b21a52785c0d2e19cc69f40c", name: "Rối loạn dung nạp glucose (IGT)"},
  {id: "4d84106da733703b7685b01cc49aa11a", name: "Rối loạn đường huyết lúc đói (IFG)"}
] AS row
MERGE (n:RiskFactor {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "bd88de38ebd51cc4778a29a931ab2dea", name: "Khát nhiều"},
  {id: "ad068ef0088e7426e2c31f714b7e442f", name: "Tiểu nhiều"},
  {id: "edb2b374a890787e1ec93ee8c3a75249", name: "Nhìn mờ"},
  {id: "c71f68101754e8f163d6e7e689510d42", name: "Mệt mỏi"},
  {id: "f9829f06a205addea2be5be0862e6ec8", name: "Sụt cân"}
] AS row
MERGE (n:Symptom {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "17c521a57793c2963b558c9e2cdc6733", name: "Chế độ dinh dưỡng"},
  {id: "602d425cb8e033b4c75cd8e1c52e5fff", name: "Vận động thể lực"},
  {id: "0febfefa9ff6ff5ae59aab7464f60c7a", name: "Thuốc hạ đường huyết"},
  {id: "a36cd83d61ee5659ace0c3aa3fc8f368", name: "Insulin"},
  {id: "f7b56f9a4e0deb09e6058898022c7d60", name: "Metformin"},
  {id: "319711cc4e9bd2ca14fc792986578172", name: "Sulfonylureas"},
  {id: "5784a6561b95df717dc7471975e780e2", name: "Thuốc ức chế SGLT-2"},
  {id: "bf4622a2c47fcd8fc794a37830b09ea3", name: "Kiểm soát huyết áp"},
  {id: "fa5c759c21fd6128a783a49b97319f93", name: "Statins"},
  {id: "449bbdb794a5111ce912643950c7e313", name: "Chăm sóc bàn chân"}
] AS row
MERGE (n:Treatment {id: row.id})
SET n:Entity, n.name = row.name
}

CALL {
UNWIND [
  {id: "65321b215a69674fbb85d19e65b26eb1", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "5164ed3280792351e7012fccc98acd2b", evidence_ids: ["d7a2706c0efcb3813e46485e51e8d08c"], evidence_texts: ["Diabetes causes blindness, kidney failure, heart attacks, stroke and lower limb amputation."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Complications & mortality (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "a77091d93584e73fe8925fd3e3333b89", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "f0d85dbd806aa42ed769abc384cba50b", evidence_ids: ["a95dbdb107b53c27ad2683ff90cc3549"], evidence_texts: ["Diabetes causes blindness, kidney failure, heart attacks, stroke and lower limb amputation."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Complications & mortality (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "cc6ba56bf58d86ee18ea8634c5d002a3", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "3576351437a39aeab98585492a06240b", evidence_ids: ["d035f2f4ce318071c68d1d8510a5dbfa"], evidence_texts: ["Diabetes causes blindness, kidney failure, heart attacks, stroke and lower limb amputation."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Complications & mortality (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "a869c7bbc1d1964e684eb601a114938c", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "43a4fe86a8cd37d688fb4be461a5af3e", evidence_ids: ["8e1a59dd53412673f801e3abe6ccb963"], evidence_texts: ["Diabetes causes blindness, kidney failure, heart attacks, stroke and lower limb amputation."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Complications & mortality (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "6be68c9b8df8a0915d6aac64042ce871", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "3bce49f731c64fd2dfe005ec1cec5f59", evidence_ids: ["6f789a9388f1263c3a31b13f5a3dfd61"], evidence_texts: ["Diabetes causes blindness, kidney failure, heart attacks, stroke and lower limb amputation."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Complications & mortality (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "24cb639170f9b23445b27fea2f62606a", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "5763ba6ccd91d4075b2abb182c02eb49", evidence_ids: ["cd04a258d2be821d6163a6b5691faa69"], evidence_texts: ["In 2023, diabetes and kidney disease due to diabetes caused around 2.4 million deaths."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Complications & mortality (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "e21eb4aefd19bd693dc558956582a161", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "25ab639875e76660b7646886de175f3b", evidence_ids: ["a98e1418b5cde1ee7c23dcf60061cbd5"], evidence_texts: ["Hyperglycaemia, also called raised blood glucose or raised blood sugar, is a common effect of uncontrolled diabetes and over time leads to serious damage to many of the body's systems, especially the nerves and blood vessels."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Overview (Page 1-2)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "89dcd7b15b61ab834cd2e31ee78ff1d2", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "c44f4f428e2908642be5c78bfb4d8865", evidence_ids: ["68895038b17fc9815b07198e206e588d"], evidence_texts: ["Many people with diabetes develop problems with their feet from nerve damage and poor blood flow. This can cause foot ulcers and may lead to amputation."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Symptoms & complications (Page 2)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "cfc51e06cf1815ad34c0a5e9397cb31c", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "25ab639875e76660b7646886de175f3b", evidence_ids: ["18c0f53254bea4e45ebee2a93328d54e"], evidence_texts: ["Over time, type 2 diabetes can cause serious damage to the body, especially nerves and blood vessels."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Type 2 diabetes (Page 3)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "4b4f2c3eb52df308ad4790c361acf931", subject_id: "aea356d6ad39e48113cc6f34c4404d73", object_id: "5164ed3280792351e7012fccc98acd2b", evidence_ids: ["a82f906ee55000a101c85d9c113d453a"], evidence_texts: ["eye exams to screen for retinopathy (which causes blindness)."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:CO_BIEN_CHUNG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "fe0085a851da007a083e9c75d85969e5", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "bd88de38ebd51cc4778a29a931ab2dea", evidence_ids: ["963c04dc55d71c5cadf3f9717ef48615"], evidence_texts: ["Symptoms of diabetes include: feeling very thirsty; needing to urinate more often than usual; blurred vision; feeling tired; losing weight unintentionally."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Symptoms & complications (Page 2)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "1f2c51ab08fdfdee8014f28ebe75e645", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "ad068ef0088e7426e2c31f714b7e442f", evidence_ids: ["7037a20cdbfb1938bb289a436e671798"], evidence_texts: ["Symptoms of diabetes include: feeling very thirsty; needing to urinate more often than usual; blurred vision; feeling tired; losing weight unintentionally."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Symptoms & complications (Page 2)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "e9e2f5066da8dbf68888a09b18d96726", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "edb2b374a890787e1ec93ee8c3a75249", evidence_ids: ["49addd084163a34eeeb425930b69ae3d"], evidence_texts: ["Symptoms of diabetes include: feeling very thirsty; needing to urinate more often than usual; blurred vision; feeling tired; losing weight unintentionally."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Symptoms & complications (Page 2)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "7c2687959ba54b40979a7c02713a0c5f", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "c71f68101754e8f163d6e7e689510d42", evidence_ids: ["657daea7f84e33bd1396c8afd8c514dc"], evidence_texts: ["Symptoms of diabetes include: feeling very thirsty; needing to urinate more often than usual; blurred vision; feeling tired; losing weight unintentionally."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Symptoms & complications (Page 2)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "90af0615a480067ad04e6169ab2062b6", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "f9829f06a205addea2be5be0862e6ec8", evidence_ids: ["37001a3e1f8af95e6c2b50b0d9f210f6"], evidence_texts: ["Symptoms of diabetes include: feeling very thirsty; needing to urinate more often than usual; blurred vision; feeling tired; losing weight unintentionally."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Symptoms & complications (Page 2)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:CO_TRIEU_CHUNG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "1b317fa4713bb456af42f810f291ccfe", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "b4ecc6532d1cd224ce6f3257bbac40c4", evidence_ids: ["fbe8d7a820bbf09a55dccdb8e0bba0d7"], evidence_texts: ["A healthy diet, regular physical activity, maintaining a normal body weight and avoiding tobacco use are ways to prevent or delay the onset of type 2 diabetes."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Prevention & treatment (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "b117fe46aa3aa54d95010f6c2f10c058", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "3ff155bbd04be6f67efe708df5f96a8f", evidence_ids: ["40c2113bc365bc83a307213307789aeb"], evidence_texts: ["Factors that contribute to developing type 2 diabetes include being overweight, not getting enough exercise, and genetics."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Type 2 diabetes (Page 3)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "11eebd836a06fc6fed7d90eddd661853", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "39ff0393efd8431aa8ce27c36bc3b904", evidence_ids: ["77dad76afeff03e3889df52830a169cb"], evidence_texts: ["Factors that contribute to developing type 2 diabetes include being overweight, not getting enough exercise, and genetics."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Type 2 diabetes (Page 3)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "b25d59fcd23506ef70b2cb7cd544c49b", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "433ec74aeb5635557aa1d6b52322eb30", evidence_ids: ["2441e30f245357a9c26792d44fed8e74"], evidence_texts: ["Factors that contribute to developing type 2 diabetes include being overweight, not getting enough exercise, and genetics."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Type 2 diabetes (Page 3)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "cf699cad1c29821b849de566a554227d", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "da3e276511de669d1bffd10c90ed31e5", evidence_ids: ["28ba035e4992d5c32a1fc74de55103fe"], evidence_texts: ["These women and possibly their children are also at increased risk of type 2 diabetes in the future."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Gestational diabetes (Page 3-4)"], evidence_populations: ["general"], evidence_uncertain: [true], evidence_conditional: [false]},
  {id: "d07af5db5129b45f4b4f6af6120fae43", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "649f0a13b21a52785c0d2e19cc69f40c", evidence_ids: ["d5cdaf897a436e00bbd5335b83ff9794"], evidence_texts: ["People with IGT or IFG are at high risk of progressing to type 2 diabetes, although this is not inevitable."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Impaired glucose tolerance and impaired fasting glycaemia (Page 4)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "fd97db22c652176c66a233ea85cd72dc", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "4d84106da733703b7685b01cc49aa11a", evidence_ids: ["059bd6a95d966f91d32bc2303d8933e4"], evidence_texts: ["People with IGT or IFG are at high risk of progressing to type 2 diabetes, although this is not inevitable."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Impaired glucose tolerance and impaired fasting glycaemia (Page 4)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:CO_YEU_TO_NGUY_CO]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "2f2b73c128e37caa32a1ee33390b8259", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "17c521a57793c2963b558c9e2cdc6733", evidence_ids: ["ffd1b4016c0066a6cd63c6e76a64333f"], evidence_texts: ["Diabetes can be treated with diet, physical activity and medication, and its consequences avoided through regular screening for complications and timely treatment."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Prevention & treatment (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "114a6f458f467cd0388758d2715d9782", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "602d425cb8e033b4c75cd8e1c52e5fff", evidence_ids: ["86da5101265d81fb5d1c35fec7b6be1a"], evidence_texts: ["Diabetes can be treated with diet, physical activity and medication, and its consequences avoided through regular screening for complications and timely treatment."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Prevention & treatment (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "dd70e59f74882d0470ad467a29dfb9c1", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "0febfefa9ff6ff5ae59aab7464f60c7a", evidence_ids: ["66fc26b1733b4acdf9925f95c7c85178"], evidence_texts: ["Diabetes can be treated with diet, physical activity and medication, and its consequences avoided through regular screening for complications and timely treatment."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Prevention & treatment (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "273898e7f99b7d8128812c8ea9be3c7a", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "a36cd83d61ee5659ace0c3aa3fc8f368", evidence_ids: ["93b49cf123556f3c786b82a3ed45aa67"], evidence_texts: ["Type 1 diabetes (previously known as insulin-dependent, juvenile or childhood-onset) is characterized by deficient insulin production and requires daily administration of insulin."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Type 1 diabetes (Page 2-3)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "e0e67be28cbf9cff1f2656dc0e27a6f1", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "f7b56f9a4e0deb09e6058898022c7d60", evidence_ids: ["a1db7004263316f5db15a0723b8285e2"], evidence_texts: ["Some examples include: metformin; sulfonylureas; sodium-glucose co-transporters type 2 (SGLT-2) inhibitors."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [true]},
  {id: "58b281b91e9d6828334efba5f839e3f1", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "319711cc4e9bd2ca14fc792986578172", evidence_ids: ["28d3bf1a1897e6022ca2985aae531e9b"], evidence_texts: ["Some examples include: metformin; sulfonylureas; sodium-glucose co-transporters type 2 (SGLT-2) inhibitors."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [true]},
  {id: "5d819e30b8bd6a8f28ecfd129a1e28ba", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "5784a6561b95df717dc7471975e780e2", evidence_ids: ["7ef96fa19b30163140b08312f03d2325"], evidence_texts: ["Some examples include: metformin; sulfonylureas; sodium-glucose co-transporters type 2 (SGLT-2) inhibitors."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [true]},
  {id: "9ba746bcd306f266cff1ac12fbe669b1", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "a36cd83d61ee5659ace0c3aa3fc8f368", evidence_ids: ["b4a7e71ee26a1366a7fddb987b9d9f08"], evidence_texts: ["These can include insulin injections or other medicines."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [true]},
  {id: "21a8d803a3a686688f1d20b2b46f5f7b", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "bf4622a2c47fcd8fc794a37830b09ea3", evidence_ids: ["eadb91d6e5554cc145d49eac310aba63"], evidence_texts: ["Along with medicines to lower blood sugar, people with diabetes often need medications to lower their blood pressure and statins to reduce the risk of complications."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "c30b5e4b285409ae11d5d3eef6c0e297", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "fa5c759c21fd6128a783a49b97319f93", evidence_ids: ["b67ba916fae3ec7e844c7272282ac847"], evidence_texts: ["Along with medicines to lower blood sugar, people with diabetes often need medications to lower their blood pressure and statins to reduce the risk of complications."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "8eaa4c8bd1e03c5bf16ba16b73cf738d", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "449bbdb794a5111ce912643950c7e313", evidence_ids: ["e4ca9865f97060ae0012758ec40f7970"], evidence_texts: ["Additional medical care may be needed to treat the effects of diabetes: foot care to treat ulcers; screening and treatment for kidney disease; eye exams to screen for retinopathy (which causes blindness)."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [true]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DIEU_TRI_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "3d6705ca32a98ef549a3cbcca206459e", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "f1f62bfd99c83d913932601fc9fc0790", evidence_ids: ["cc2edeb0ad62df6c2215b8dc452336b5"], evidence_texts: ["The best way to detect diabetes early is to get regular check-ups and blood tests with a health-care provider."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Type 2 diabetes (Page 3)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "1d74df5ffc556b3d8cebcd345bc0b6cd", subject_id: "3310e9ca32e64dac72f52babef13960b", object_id: "e1d081f02a06769e64d1e6a417470906", evidence_ids: ["f1a31519a8a65e398a207c75d0c6882d"], evidence_texts: ["Gestational diabetes is diagnosed through prenatal screening, rather than through reported symptoms."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Gestational diabetes (Page 3-4)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "c431832bea52cbbaa987d287f7156791", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "f1f62bfd99c83d913932601fc9fc0790", evidence_ids: ["5fcc81e63ba34c79eb73f5f8fe41bc6a"], evidence_texts: ["Early diagnosis can be accomplished through relatively inexpensive testing of blood glucose."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DUOC_CHAN_DOAN_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "46438b53399ad86de75c771cd3aff5eb", subject_id: "16c8ec6c83295ad0d3d43135c3afaa05", object_id: "53861420c5e7b83573052d46d0986de3", evidence_ids: ["00a9ea681760accca34f805adbca1fca"], evidence_texts: ["Additional medical care may be needed to treat the effects of diabetes: foot care to treat ulcers; screening and treatment for kidney disease; eye exams to screen for retinopathy (which causes blindness)."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "2d2c017fd8d67461e00c67bd2103510c", subject_id: "aea356d6ad39e48113cc6f34c4404d73", object_id: "40451e247b08e3fbb8c1e1168bf620e1", evidence_ids: ["6367cb1b24af5a9ec8294fdb9d856d72"], evidence_texts: ["Additional medical care may be needed to treat the effects of diabetes: foot care to treat ulcers; screening and treatment for kidney disease; eye exams to screen for retinopathy (which causes blindness)."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Diagnosis and treatment (Page 4-5)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:DUOC_TAM_SOAT_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "c2f37704bec92018dabdb9cf19bb5860", subject_id: "9067b51f49ed7710d6c0c9b16b216f55", object_id: "16c8ec6c83295ad0d3d43135c3afaa05", evidence_ids: ["ebba5146b057abc5546ca3a9e3752b72"], evidence_texts: ["Type 1 diabetes (previously known as insulin-dependent, juvenile or childhood-onset) is characterized by deficient insulin production and requires daily administration of insulin."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Type 1 diabetes (Page 2-3)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "0e87fec3773a7d016d4eb60ee3a43024", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "16c8ec6c83295ad0d3d43135c3afaa05", evidence_ids: ["f487b8700467541bbbf344a15bad9b9d"], evidence_texts: ["More than 95% of people with diabetes have type 2 diabetes."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Type 2 diabetes (Page 3)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "f26a72ebfaad6082382d476b9c055bd1", subject_id: "3310e9ca32e64dac72f52babef13960b", object_id: "16c8ec6c83295ad0d3d43135c3afaa05", evidence_ids: ["72cd4a6e8be6291a53d9a049950ca863"], evidence_texts: ["Gestational diabetes occurs during pregnancy."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Gestational diabetes (Page 3-4)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:LA_PHAN_LOAI_CUA]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "be70aed99c0667ccbc6c7e2ad0f378bf", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "17c521a57793c2963b558c9e2cdc6733", evidence_ids: ["cfe937c20b79aa11ad8ea69125fdba63"], evidence_texts: ["A healthy diet, regular physical activity, maintaining a normal body weight and avoiding tobacco use are ways to prevent or delay the onset of type 2 diabetes."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Prevention & treatment (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]},
  {id: "79bb0e5b9e1a0120f77d0563aa38b993", subject_id: "24a72f792b462e70385dea8c94d65919", object_id: "602d425cb8e033b4c75cd8e1c52e5fff", evidence_ids: ["aed30a55acad2603019a56ededac98f5"], evidence_texts: ["A healthy diet, regular physical activity, maintaining a normal body weight and avoiding tobacco use are ways to prevent or delay the onset of type 2 diabetes."], evidence_source_urls: ["https://www.who.int/news-room/fact-sheets/detail/diabetes"], evidence_sections: ["Key facts - Prevention & treatment (Page 1)"], evidence_populations: ["general"], evidence_uncertain: [false], evidence_conditional: [false]}
] AS row
MATCH (a:Entity {id: row.subject_id}), (b:Entity {id: row.object_id})
MERGE (a)-[r:PHONG_NGUA_BANG]->(b)
SET r.id = row.id, r.evidence_ids = row.evidence_ids, r.evidence_texts = row.evidence_texts, r.evidence_source_urls = row.evidence_source_urls, r.evidence_sections = row.evidence_sections, r.evidence_populations = row.evidence_populations, r.evidence_uncertain = row.evidence_uncertain, r.evidence_conditional = row.evidence_conditional, r.evidence_count = size(row.evidence_ids)
}

CALL {
UNWIND [
  {id: "3b219fdb618fe43b21784612ae0ef9ed", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Key facts (Page 1)", text: "The number of people living with diabetes rose from 200 million in 1990 to 830 million in 2022. Prevalence has been rising more rapidly in low- and middle-income countries than in high-income countries. More than half of people living with diabetes did not take medication for their diabetes in 2022. Diabetes treatment coverage was lowest in low- and middle-income countries.", block_index: 0},
  {id: "a3412df99a98d1c0f0472b86b7499fef", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Key facts - Complications & mortality (Page 1)", text: "Diabetes causes blindness, kidney failure, heart attacks, stroke and lower limb amputation. In 2023, diabetes and kidney disease due to diabetes caused around 2.4 million deaths. In addition, around 10% of cardiovascular deaths were caused by high blood glucose.", block_index: 1},
  {id: "d8db12b592fd95e636215825d3a5aa30", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Key facts - Prevention & treatment (Page 1)", text: "A healthy diet, regular physical activity, maintaining a normal body weight and avoiding tobacco use are ways to prevent or delay the onset of type 2 diabetes. Diabetes can be treated with diet, physical activity and medication, and its consequences avoided through regular screening for complications and timely treatment.", block_index: 2},
  {id: "cc44b5e2b15d3f97f5d78f32bdd554ca", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Overview (Page 1-2)", text: "Diabetes is a chronic disease that occurs either when the pancreas does not produce enough insulin or when the body cannot effectively use the insulin it produces. Insulin is a hormone that regulates blood glucose. Hyperglycaemia, also called raised blood glucose or raised blood sugar, is a common effect of uncontrolled diabetes and over time leads to serious damage to many of the body's systems, especially the nerves and blood vessels. In 2022, 14% of adults aged 18 years and older were living with diabetes, an increase from 7% in 1990. More than half (59%) of adults aged 30 years and over living with diabetes were not taking medication for their diabetes in 2022.", block_index: 3},
  {id: "fd011790e5fe956176995f58ed5c9a10", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Symptoms & complications (Page 2)", text: "Symptoms of diabetes include: feeling very thirsty; needing to urinate more often than usual; blurred vision; feeling tired; losing weight unintentionally. Over time, diabetes can damage blood vessels in the heart, eyes, kidneys and nerves. People with diabetes have a higher risk of health problems including heart attack, stroke and kidney failure. Diabetes can cause permanent vision loss by damaging blood vessels in the eyes. Many people with diabetes develop problems with their feet from nerve damage and poor blood flow. This can cause foot ulcers and may lead to amputation.", block_index: 4},
  {id: "74a8ae8cf3976799d0dc18e82c7bcb67", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Type 1 diabetes (Page 2-3)", text: "Type 1 diabetes (previously known as insulin-dependent, juvenile or childhood-onset) is characterized by deficient insulin production and requires daily administration of insulin. In 2025 there were around 9.5 million people with type 1 diabetes, with more than 500 000 new cases diagnosed; the majority of them live in high-income countries. Neither its cause nor the means to prevent it are known.", block_index: 5},
  {id: "bdd490ec7ce98b46a4989a03296cf22c", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Type 2 diabetes (Page 3)", text: "Type 2 diabetes affects how your body uses sugar (glucose) for energy. It stops the body from using insulin properly, which can lead to high levels of blood sugar if not treated. Over time, type 2 diabetes can cause serious damage to the body, especially nerves and blood vessels. Type 2 diabetes is often preventable. Factors that contribute to developing type 2 diabetes include being overweight, not getting enough exercise, and genetics. Early diagnosis is important to prevent the worst effects of type 2 diabetes. The best way to detect diabetes early is to get regular check-ups and blood tests with a health-care provider. More than 95% of people with diabetes have type 2 diabetes.", block_index: 6},
  {id: "df716e204ecdfd8e18b6c217eaf16bdb", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Gestational diabetes (Page 3-4)", text: "Gestational diabetes is hyperglycaemia with blood glucose values above normal but below those diagnostic of diabetes. Gestational diabetes occurs during pregnancy. Women with gestational diabetes are at an increased risk of complications during pregnancy and at delivery. These women and possibly their children are also at increased risk of type 2 diabetes in the future. Gestational diabetes is diagnosed through prenatal screening, rather than through reported symptoms.", block_index: 7},
  {id: "8866f722f5b7781d17cf1db89d7f7ef1", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Impaired glucose tolerance and impaired fasting glycaemia (Page 4)", text: "Impaired glucose tolerance (IGT) and impaired fasting glycaemia (IFG) are intermediate conditions in the transition between normality and diabetes. People with IGT or IFG are at high risk of progressing to type 2 diabetes, although this is not inevitable.", block_index: 8},
  {id: "aadc9fc8e72e38bba6ee4b149f75d5ea", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Prevention (Page 4)", text: "Lifestyle changes are the best way to prevent or delay the onset of type 2 diabetes. To help prevent type 2 diabetes and its complications, people should: reach and keep a health body weight; stay physically active with at least 150 minutes of moderate exercise each week; eat a healthy diet and avoid sugar and saturated fat; not smoke tobacco.", block_index: 9},
  {id: "87079bd2100b6c5f172a2a6972c669d2", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "Diagnosis and treatment (Page 4-5)", text: "Early diagnosis can be accomplished through relatively inexpensive testing of blood glucose. People with type 1 diabetes need insulin injections for survival. One of the most important ways to treat diabetes is to keep a healthy lifestyle. Some people with type 2 diabetes will need to take medicines to help manage their blood sugar levels. These can include insulin injections or other medicines. Some examples include: metformin; sulfonylureas; sodium-glucose co-transporters type 2 (SGLT-2) inhibitors. Along with medicines to lower blood sugar, people with diabetes often need medications to lower their blood pressure and statins to reduce the risk of complications. Additional medical care may be needed to treat the effects of diabetes: foot care to treat ulcers; screening and treatment for kidney disease; eye exams to screen for retinopathy (which causes blindness).", block_index: 10},
  {id: "f281cb970d565ce85a02a13a4fb873ea", source_key: "who_diabetes_pdf", source_url: "https://www.who.int/news-room/fact-sheets/detail/diabetes", title: "WHO Diabetes PDF", section: "WHO response (Page 5)", text: "WHO aims to stimulate and support the adoption of effective measures for the surveillance, prevention and control of diabetes and its complications, particularly in low- and middle-income countries. In April 2021 WHO launched the Global Diabetes Compact, a global initiative aiming for sustained improvements in diabetes prevention and care, with a particular focus on supporting low- and middle-income countries.", block_index: 11}
] AS row
MERGE (n:SourceParagraph {id: row.id})
SET n.source_key = row.source_key, n.source_url = row.source_url, n.title = row.title, n.section = row.section, n.text = row.text, n.block_index = row.block_index
}

MATCH (a:Entity)-[r]->(b:Entity) RETURN a, r, b;
