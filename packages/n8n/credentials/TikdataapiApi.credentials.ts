import type {
	IAuthenticateGeneric,
	ICredentialTestRequest,
	ICredentialType,
	INodeProperties,
} from 'n8n-workflow';

export class TikdataapiApi implements ICredentialType {
	name = 'tikdataapiApi';

	displayName = 'tikdataapi API';

	documentationUrl = 'https://tikdataapi.com/docs';

	properties: INodeProperties[] = [
		{
			displayName: 'API Key',
			name: 'apiKey',
			type: 'string',
			typeOptions: { password: true },
			default: '',
			required: true,
			placeholder: 'tt_live_...',
			description:
				'Key from <a href="https://tikdataapi.com/dashboard" target="_blank">tikdataapi.com/dashboard</a>. New keys start with 1,000 free credits, no card.',
		},
	];

	authenticate: IAuthenticateGeneric = {
		type: 'generic',
		properties: {
			headers: {
				'x-api-key': '={{$credentials.apiKey}}',
			},
		},
	};

	/** Free call. It reports the balance, so a green tick also proves there are credits. */
	test: ICredentialTestRequest = {
		request: {
			baseURL: 'https://api.tikdataapi.com',
			url: '/v1/me',
		},
	};
}
