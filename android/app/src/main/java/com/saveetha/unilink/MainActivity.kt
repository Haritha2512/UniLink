package com.saveetha.unilink

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.material3.Surface
import androidx.compose.ui.Modifier
import com.saveetha.unilink.navigation.UniLinkNavGraph
import com.saveetha.unilink.ui.theme.UniLinkTheme
import dagger.hilt.android.AndroidEntryPoint

@AndroidEntryPoint
class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        setContent {
            UniLinkTheme {
                Surface(
                    modifier = Modifier.fillMaxSize(),
                    color = UniLinkTheme.colors.bgBase
                ) {
                    UniLinkNavGraph()
                }
            }
        }
    }
}
