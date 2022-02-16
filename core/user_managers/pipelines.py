def get_user_roles_pipeline(service_name):
    return [
        {'$match': {'services': {'$in': [service_name]}}},
        {
            '$unwind': {
                'path': '$services',
                'preserveNullAndEmptyArrays': True
            }
        },
        {
            "$lookup": {
                'from': 'service',
                'localField': 'services',
                'foreignField': '_id',
                'as': 'role_services'
            },
        },
        {'$addFields': {
            'roles': {
                "$reduce": {
                    'input': "$role_services.roles",
                    'initialValue': [],
                    'in': {'$concatArrays': ["$$value", "$$this"]}
                }
            }
        }},
        {
            "$group": {
                "_id": "$_id",
                "UUID": {'$first': "$UUID"},
                "access_group_operations": {'$first': "$access_group_operations"},
                "access_groups": {'$first': "$access_groups"},
                "access_token": {'$first': "$access_token"},
                "chk_legitimacy": {'$first': "$chk_legitimacy"},
                "code": {'$first': "$code"},
                "company": {'$first': "$company"},
                "current_supplier": {'$first': "$current_supplier"},
                "disabled": {'$first': "$disabled"},
                "email": {'$first': "$email"},
                "hashed_password": {'$first': "$hashed_password"},
                "name": {'$first': "$name"},
                "need_chk_legitimacy": {'$first': "$need_chk_legitimacy"},
                "not_use_phone": {'$first': "$not_use_phone"},
                "obj_legitimacy": {'$first': "$obj_legitimacy"},
                "phone": {'$first': "$phone"},
                "refresh_token": {'$first': "$refresh_token"},
                "roles": {'$first': "$roles"},
                "suppliers": {'$first': "$suppliers"},
                "update_in_1c": {'$first': "$update_in_1c"},
                "upload_to_1c": {'$first': "$upload_to_1c"},
                "services": {
                    '$push': "$services"
                }
            }
        },
        {'$unset': ['role_services']}
        # { '$out': "user"}

    ]
