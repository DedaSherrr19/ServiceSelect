# import sqlite3
# request_id=input('По какой заявке принять рещение?')
# action=input('1-Одобрить, 2-Отклонить')
# connection=sqlite3.connect("service_requests.sqlite3")
# request=connection.execute(
#     "SELECT provider_id FROM road_requests WHERE id=? AND decision=0",
#     (request_id,),).fetchone()
# if action=='1':
#     provider_id=request[0]
#     cursor=connection.execute("""
#         UPDATE workshop_locations
#         SET occupied=occupied+1
#         WHERE provider_id=? and occupied<capacity
#     """, (provider_id,))
#     if cursor.rowcount==1:
#         connection.execute(
#             "UPDATE road_requests SET decision=1 WHERE id=?",(request_id,),
#         )
#         print('Заявка одобрена')
#     else:
#         print('Свободных мест нет,заявка остается в ожидании')
# elif action == "2":
#     connection.execute(
#         "UPDATE road_requests SET decision=2 WHERE id = ?",
#         (request_id,),
#     )
#     print("Заявка отклонена.")
#
# connection.commit()
# connection.close()