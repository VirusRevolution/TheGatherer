<script>
    import { get } from '../lib/api.svelte';
    import AutoComplete from './autocomplete.svelte';

    let value;

    async function getProposals(key){
        const resp = await get('user/find/'+key);
        if (resp.ok){
            const json = await resp.json();
            return json.map(user => { return { display: user.name, payload: user }});
        }
    }
</script>

<AutoComplete {getProposals} bind:value />
<pre>
    <code>
        {JSON.stringify(value, null, 2)}
    </code>
</pre>