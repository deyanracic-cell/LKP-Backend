def get_user_roles_pipeline(service_name):

    return [
        {
            '$match': {'services': {'$in': [service_name]}}
        },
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
                'as': 'services'
            },
        },
        {
            '$group': {
                '_id': '$_id',
                'services': {
                    '$push': {'$first': "$services"}
                }

            }
        },
        {
            "$project": {
                "services": "$services.roles"
            }
        }

    ]
