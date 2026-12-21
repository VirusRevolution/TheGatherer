<script>
    import { groups } from './RamanForm.svelte';
    import Samples from './RamanSampleList.svelte';

    let { raman } = $props();

    function displayValue(value, type){
        if (type === 'boolean') {
            if (value == null) return 'N/A';
            return value ? 'Yes' : 'No';
        }
        return value ?? '';
    }
</script>

<section class="raman">
    <h1>Raman spectroscopy</h1>
    <table>
        {#each groups as [group, title, fields] (group)}
            <tbody>
                <tr>
                    <th colspan="2" scope="rowgroup">{title}</th>
                </tr>
                {#each fields as [key, label, type] (key)}
                    <tr>
                        <th scope="row">{label}</th>
                        <td>{displayValue(raman[group][key], type)}</td>
                    </tr>
                {/each}
            </tbody>
        {/each}
    </table>
    <Samples {raman} />
</section>