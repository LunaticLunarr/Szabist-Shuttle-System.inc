#shuttle portal
import mysql.connector
mypass = input("MySQL password: ")
conn = mysql.connector.connect(host="localhost", user="root", password=mypass,
                               database="szabist_shuttle")
cur=conn.cursor()
next_choice = ""    #after one step the portal opens the next step itself
last_route = 0
last_bus = 0
while True:
    conn.commit()   #so it shows new changes from workbench also
    if next_choice != "":
        choice = next_choice
        next_choice = ""
    else:
        last_route = 0
        last_bus = 0
        print()
        print("--- Students ---")
        print("1. Search stops")
        print("2. Register for a pass")
        print("3. Change my stop")
        print("4. Cancel my pass")
        print("5. Passengers per bus")
        print("6. Show my pass")
        print("--- Office ---")
        print("7. Add a route")
        print("8. Add a stop")
        print("9. Add a bus")
        print("10. Add a driver")
        print("11. Show routes, buses and drivers")
        print("12. Remove something")
        print("0. Exit")
        choice = input("Choose: ")

    if choice == "0":
        break

    elif choice == "1":
        area = input("Area or landmark (e.g. Johar): ").lower()
        routes = {}
        cur.execute("SELECT route_id, route_code FROM Routes")
        for route_id, code in cur.fetchall():
            routes[route_id] = code

        found = 0
        cur.execute("SELECT stop_id, stop_name, landmark, pickup_time, route_id FROM Stops")
        for stop_id, name, landmark, time, route_id in cur.fetchall():
            if area in name.lower() or area in landmark.lower():
                print(f"{stop_id}. {name} ({landmark}) - route {routes[route_id]}, pickup for 8 AM class {time}")
                found+=1
        if found == 0:
            print("No stop found.")

    elif choice == "2" or choice == "3":
        student_id = input("Student ID (7 digits): ")
        digits = 0
        for character in student_id:
            if character in "0123456789":
                digits+=1
        if len(student_id) != 7 or digits != 7:
            print("The student ID must be 7 digits.")
            continue
        cur.execute("SELECT * FROM Student_Passes WHERE student_id = %s", (student_id,))
        passes = len(cur.fetchall())
        if choice == "2" and passes == 1:
            print("This student already has a pass.")
            continue
        if choice == "3" and passes == 0:
            print("No pass found.")
            continue

        # check which route this stop is on
        stop = input("Stop number or area (e.g. Johar): ")
        route_id=0
        cur.execute("SELECT stop_id, stop_name, landmark, route_id FROM Stops")
        stops = cur.fetchall()
        for stop_id, name, landmark, stop_route in stops:
            if str(stop_id) == stop:
                route_id=stop_route
        if route_id == 0:
            # they typed an area so show its stops
            for stop_id, name, landmark, stop_route in stops:
                if stop.lower() in name.lower() or stop.lower() in landmark.lower():
                    print(f"{stop_id}. {name} ({landmark})")
            stop = input("Stop number: ")
            for stop_id, name, landmark, stop_route in stops:
                if str(stop_id) == stop:
                    route_id=stop_route
        if route_id == 0:
            print("Wrong stop number.")
            continue
        #pick the van with least students, if its full skip it
        bus_id = 0
        fewest = 0
        cur.execute("SELECT bus_id, bus_number, capacity FROM Buses WHERE route_id = %s", (route_id,))
        for bus, number, capacity in cur.fetchall():
            sql = "SELECT COUNT(student_id) FROM Student_Passes WHERE bus_id = %s AND student_id <> %s"
            cur.execute(sql, (bus, student_id))
            passengers=cur.fetchall()[0][0]
            if passengers < capacity and (bus_id == 0 or passengers < fewest):
                bus_id=bus
                bus_number = number
                fewest = passengers
        if bus_id == 0:
            print("No free seat on this route.")
            continue

        if choice == "2":
            name = input("Full name: ")
            if len(name.split()) == 0 or len(name) > 60:
                print("Enter a name of 1 to 60 letters.")
                continue
            sql = "INSERT INTO Student_Passes (student_id, student_name, bus_id, stop_id) "
            sql += "VALUES (%s, %s, %s, %s)"
            cur.execute(sql, (student_id, name, bus_id, stop))
            conn.commit()
            print("Registered on bus", bus_number)
        else:
            sql = "UPDATE Student_Passes SET stop_id = %s, bus_id = %s WHERE student_id = %s"
            cur.execute(sql, (stop, bus_id, student_id))
            conn.commit()
            print("Stop changed. Your bus is", bus_number)

    elif choice == "4":
        student_id = input("Student ID: ")
        cur.execute("SELECT * FROM Student_Passes WHERE student_id = %s", (student_id,))
        if len(cur.fetchall()) == 0:
            print("No pass found.")
        else:
            cur.execute("DELETE FROM Student_Passes WHERE student_id = %s", (student_id,))
            conn.commit()
            print("Pass cancelled.")

    elif choice == "5":
        counts={}
        cur.execute("SELECT bus_id, COUNT(student_id) FROM Student_Passes GROUP BY bus_id")
        for bus_id, passengers in cur.fetchall():
            counts[bus_id] = passengers
        cur.execute("SELECT bus_id, bus_number FROM Buses")
        for bus_id, bus_number in cur.fetchall():
            if bus_id in counts:
                print(f"{bus_number}: {counts[bus_id]} passengers")
            else:
                print(f"{bus_number}: 0 passengers")
    elif choice == "6":
        student_id = input("Student ID: ")
        sql = "SELECT student_name, bus_id, stop_id FROM Student_Passes WHERE student_id = %s"
        cur.execute(sql, (student_id,))
        passes = cur.fetchall()
        if len(passes) == 0:
            print("No pass found.")
            continue

        # pass table only has ids so get the names from other tables
        name, bus_id, stop_id = passes[0]
        cur.execute("SELECT bus_number, route_id FROM Buses WHERE bus_id = %s", (bus_id,))
        bus_number, route_id = cur.fetchall()[0]
        cur.execute("SELECT route_name FROM Routes WHERE route_id = %s", (route_id,))
        route=cur.fetchall()[0][0]
        cur.execute("SELECT stop_name, pickup_time FROM Stops WHERE stop_id = %s", (stop_id,))
        stop, time = cur.fetchall()[0]
        print("Name:", name)
        print("Bus:", bus_number)
        print("Route:", route)
        print("Stop:", stop)
        print("Pickup for 8 AM class:", time)

    # office part, pressing Enter with nothing typed goes back
    elif choice == "7":
        name = input("Route name (Enter = go back): ")
        if len(name.split()) == 0:
            continue
        new_id = 1
        same = 0
        cur.execute("SELECT route_id, route_name FROM Routes")
        for route_id, route_name in cur.fetchall():
            if route_id >= new_id:
                new_id = route_id + 1    #next free number
            if route_name.lower() == name.lower():
                same+=1
        if same > 0 or len(name) > 60:
            print("This route already exists or the name is too long. Try again.")
            next_choice = "7"
            continue
        code = "R" + str(new_id)
        sql = "INSERT INTO Routes (route_id, route_code, route_name) VALUES (%s, %s, %s)"
        cur.execute(sql, (new_id, code, name))
        conn.commit()
        print(f"Route {code} {name} added. Now add its stops.")
        last_route = new_id
        next_choice = "8"

    elif choice == "8" or choice == "9":
        # stops and buses both need a route
        if last_route == 0:
            cur.execute("SELECT route_id, route_code, route_name FROM Routes")
            routes = cur.fetchall()
            for route_id, code, name in routes:
                print(f"{route_id}. {code} {name}")
            route = input("Which route? Type its number (Enter = go back): ").upper()
            if route == "":
                continue
            for route_id, code, name in routes:
                if str(route_id) == route or code == route:
                    last_route = route_id
            if last_route == 0:
                print("Please type a number from the list.")
                next_choice = choice
                continue

        if choice == "8":
            more = "yes"
            name = input("Stop name (Enter = finish): ")
            if len(name.split()) == 0 or name.lower() in ["no", "0", "done", "exit"]:
                more = "no"
            else:
                landmark = input("Landmark near it (Enter = skip): ")
                if len(landmark.split()) == 0:
                    landmark = name
                new_id = 1
                same = 0
                cur.execute("SELECT stop_id, stop_name, route_id FROM Stops")
                for stop_id, stop_name, stop_route in cur.fetchall():
                    if stop_id >= new_id:
                        new_id = stop_id + 1
                    if stop_name.lower() == name.lower() and stop_route == last_route:
                        same+=1
                if same > 0 or len(name) > 60 or len(landmark) > 80:
                    print("This stop is already on this route or the name is too long. Try again.")
                    next_choice = "8"
                    continue

                # a wrong time only asks the time again, not the whole stop
                good = 0
                while good == 0:
                    time = input("Morning pickup time (like 7:05, Enter = cancel this stop): ").upper()
                    if time == "":
                        break
                    time = time.replace("AM", "").replace(" ", "").replace(".", ":")
                    if len(time) < 3:
                        time = time + ":00"    #7 means 7:00
                    if len(time) == 4:
                        time = "0" + time
                    digits = 0
                    for character in time:
                        if character in "0123456789":
                            digits+=1
                    if len(time) != 5 or digits != 4 or time[2] != ":" or time > "11:59" or time[3] > "5":
                        print("Wrong time. Write it like 7:05")
                    else:
                        good = 1
                if good == 1:
                    sql = "INSERT INTO Stops (stop_id, stop_name, landmark, pickup_time, route_id) "
                    sql += "VALUES (%s, %s, %s, %s, %s)"
                    cur.execute(sql, (new_id, name, landmark, time + " AM", last_route))
                    conn.commit()
                    print(f"Stop {name} added.")
                more = input("Add another stop? (yes/no): ").lower()

            if more == "yes" or more == "y":
                next_choice = "8"
                continue
            cur.execute("SELECT * FROM Buses WHERE route_id = %s", (last_route,))
            if len(cur.fetchall()) == 0:
                bus = input("This route has no bus yet. Add one now? (yes/no): ").lower()
                if bus == "yes" or bus == "y":
                    next_choice = "9"
        else:
            seats = input("How many seats? (Enter = 14): ")
            if seats == "":
                seats = "14"
            digits = 0
            for character in seats:
                if character in "0123456789":
                    digits+=1
            if digits != len(seats) or digits > 2 or int(seats) == 0:
                print("Seats must be a number from 1 to 99. Try again.")
                next_choice = "9"
                continue
            new_id = 1
            numbers = []
            cur.execute("SELECT bus_id, bus_number FROM Buses")
            for bus_id, bus_number in cur.fetchall():
                numbers.append(bus_number)
                if bus_id >= new_id:
                    new_id = bus_id + 1
            # bus number is made from the route, route 4 has SZB-401 then SZB-402
            count = last_route * 100 + 1
            while f"SZB-{count}" in numbers:
                count+=1
            number = f"SZB-{count}"
            sql = "INSERT INTO Buses (bus_id, bus_number, capacity, route_id) VALUES (%s, %s, %s, %s)"
            cur.execute(sql, (new_id, number, seats, last_route))
            conn.commit()
            print(f"Bus {number} added. Now add its driver.")
            last_bus = new_id
            next_choice = "10"

    elif choice == "10":
        if last_bus == 0:
            cur.execute("SELECT bus_id, bus_number FROM Buses")
            buses = cur.fetchall()
            for bus_id, bus_number in buses:
                print(f"{bus_id}. {bus_number}")
            bus = input("Which bus? Type its number (Enter = go back): ").upper()
            if bus == "":
                continue
            for bus_id, bus_number in buses:
                if str(bus_id) == bus or bus_number == bus:
                    last_bus = bus_id
            if last_bus == 0:
                print("Please type a number from the list.")
                next_choice = "10"
                continue
        name = input("Driver name (Enter = go back): ")
        if len(name.split()) == 0:
            continue
        phone = input("Phone (11 digits): ")
        digits = 0
        for character in phone:
            if character in "0123456789":
                digits+=1
        new_id = 1
        same = 0
        cur.execute("SELECT driver_id, phone FROM Drivers")
        for driver_id, driver_phone in cur.fetchall():
            if driver_id >= new_id:
                new_id = driver_id + 1
            if driver_phone == phone:
                same+=1
        if len(phone) != 11 or digits != 11 or same > 0 or len(name) > 60:
            print("The phone must be 11 digits and not used by another driver. Try again.")
            next_choice = "10"
            continue
        sql = "INSERT INTO Drivers (driver_id, driver_name, phone, bus_id) VALUES (%s, %s, %s, %s)"
        cur.execute(sql, (new_id, name, phone, last_bus))
        conn.commit()
        print(f"Driver {name} added.")

    elif choice == "11":
        cur.execute("SELECT bus_id, bus_number, capacity, route_id FROM Buses")
        buses = cur.fetchall()
        cur.execute("SELECT driver_name, phone, bus_id FROM Drivers")
        drivers = cur.fetchall()
        cur.execute("SELECT route_id, route_code, route_name FROM Routes")
        for route_id, code, name in cur.fetchall():
            print(f"{code} {name}")
            for bus_id, bus_number, capacity, bus_route in buses:
                if bus_route == route_id:
                    print(f"    {bus_number}, {capacity} seats")
                    for driver_name, phone, driver_bus in drivers:
                        if driver_bus == bus_id:
                            print(f"        Driver: {driver_name}, {phone}")

    elif choice == "12":
        print("1. Route")
        print("2. Stop")
        print("3. Bus")
        print("4. Driver")
        kind = input("What do you want to remove? (Enter = go back): ")
        if kind == "1":
            cur.execute("SELECT route_id, route_code, route_name FROM Routes")
        elif kind == "2":
            cur.execute("SELECT stop_id, stop_name, landmark FROM Stops")
        elif kind == "3":
            cur.execute("SELECT bus_id, bus_number, capacity FROM Buses")
        elif kind == "4":
            cur.execute("SELECT driver_id, driver_name, phone FROM Drivers")
        elif kind == "":
            continue
        else:
            print("Please type 1, 2, 3 or 4.")
            next_choice = "12"
            continue
        # show the list so nobody has to remember numbers
        rows = cur.fetchall()
        for row in rows:
            if kind == "3":
                print(f"{row[0]}. {row[1]}, {row[2]} seats")
            else:
                print(f"{row[0]}. {row[1]} {row[2]}")
        number = input("Which one? Type its number (Enter = go back): ").upper()
        found = 0
        for row in rows:
            if str(row[0]) == number or (kind in "13" and row[1] == number):
                found = row[0]
                title = row[1]
                if kind == "1":
                    title = f"{row[1]} {row[2]}"
        if found == 0:
            print("Nothing was removed.")
            continue

        # find everything which goes with it
        bus_ids = []
        stop_ids = []
        moves = []
        if kind == "1":
            cur.execute("SELECT bus_id FROM Buses WHERE route_id = %s", (found,))
            for row in cur.fetchall():
                bus_ids.append(row[0])
            cur.execute("SELECT stop_id FROM Stops WHERE route_id = %s", (found,))
            for row in cur.fetchall():
                stop_ids.append(row[0])
        elif kind == "2":
            stop_ids.append(found)
        elif kind == "3":
            bus_ids.append(found)
        students = []
        cur.execute("SELECT student_id, bus_id, stop_id FROM Student_Passes")
        for student_id, bus_id, stop_id in cur.fetchall():
            if bus_id in bus_ids or stop_id in stop_ids:
                students.append(student_id)

        if kind == "1":
            print(f"This also removes its {len(stop_ids)} stops, {len(bus_ids)} buses with their drivers, and {len(students)} student passes.")
        elif kind == "2":
            print(f"{len(students)} student passes use this stop and will be cancelled.")
        elif kind == "3":
            # move the students to other vans of the same route
            cur.execute("SELECT route_id FROM Buses WHERE bus_id = %s", (found,))
            route_id = cur.fetchall()[0][0]
            cur.execute("SELECT bus_id, capacity FROM Buses WHERE route_id = %s AND bus_id <> %s", (route_id, found))
            for bus_id, capacity in cur.fetchall():
                cur.execute("SELECT COUNT(student_id) FROM Student_Passes WHERE bus_id = %s", (bus_id,))
                free = capacity - cur.fetchall()[0][0]
                while free > 0 and len(moves) < len(students):
                    moves.append(bus_id)
                    free = free - 1
            if len(moves) < len(students):
                print(f"{len(students)} students use this bus and there is no space for them on another bus of this route.")
                print("Add a bus to this route first (option 9), then remove this one.")
                continue
            print(f"Its driver is also removed. {len(students)} students will move to another bus of this route.")

        sure = input(f"Remove {title}? Type yes: ").lower()
        if sure != "yes":
            print("Nothing was removed.")
            continue
        if kind == "3":
            for i in range(len(students)):
                cur.execute("UPDATE Student_Passes SET bus_id = %s WHERE student_id = %s", (moves[i], students[i]))
        else:
            for student_id in students:
                cur.execute("DELETE FROM Student_Passes WHERE student_id = %s", (student_id,))
        for bus_id in bus_ids:
            cur.execute("DELETE FROM Drivers WHERE bus_id = %s", (bus_id,))
            cur.execute("DELETE FROM Buses WHERE bus_id = %s", (bus_id,))
        for stop_id in stop_ids:
            cur.execute("DELETE FROM Stops WHERE stop_id = %s", (stop_id,))
        if kind == "1":
            cur.execute("DELETE FROM Routes WHERE route_id = %s", (found,))
        elif kind == "4":
            cur.execute("DELETE FROM Drivers WHERE driver_id = %s", (found,))
        conn.commit()
        print(f"{title} removed.")
    else:
        print("Invalid choice.")

conn.close()
